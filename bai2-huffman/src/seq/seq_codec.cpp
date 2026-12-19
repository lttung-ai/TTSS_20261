#include "seq/seq_codec.hpp"

#include "common/canonical.hpp"
#include "common/format.hpp"

#include <algorithm>
#include <stdexcept>
#include <string>

namespace huf {

// =============================================================== NÉN (T1-06)
void compress_seq(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t) {
    const uint64_t n = in.size();
    const uint32_t chunk = opt.chunk;
    if (chunk == 0) throw std::runtime_error("chunk_size phải lớn hơn 0");
    const uint64_t num_chunks = n == 0 ? 0 : (n + chunk - 1) / chunk;

    // 1. histogram
    Freq freq{};
    { ScopedTimer st(t.hist); freq = count_frequencies_seq(in.data(), n); }

    // 2. độ dài mã (<= 15) và mã chuẩn tắc
    CodeLens len{};
    CanonicalCode cc;
    { ScopedTimer st(t.tree); len = build_code_lengths(freq, kMaxCodeLen); cc = assign_canonical(len); }

    ScopedTimer st_encode(t.encode);   // phần còn lại: kích thước chunk, header, ghi bit

    // 3. số bit từng chunk, offset (chế độ pad: mỗi chunk làm tròn lên bội của 8 bit)
    Header h;
    h.flags = 0;
    h.original_size = n;
    h.chunk_size = chunk;
    h.num_chunks = num_chunks;
    h.code_len = len;
    for (int s = 0; s < 256; ++s) h.max_code_len = std::max<uint8_t>(h.max_code_len, len[static_cast<size_t>(s)]);
    h.chunk_bit_offset.resize(static_cast<size_t>(num_chunks));

    std::vector<uint64_t> chunk_bits(static_cast<size_t>(num_chunks));
    uint64_t offset_bits = 0, payload_bits = 0;
    for (uint64_t c = 0; c < num_chunks; ++c) {
        const uint64_t begin = c * chunk, end = std::min<uint64_t>(n, begin + chunk);
        uint64_t bits = 0;
        for (uint64_t i = begin; i < end; ++i) bits += len[in[static_cast<size_t>(i)]];
        chunk_bits[static_cast<size_t>(c)] = bits;
        h.chunk_bit_offset[static_cast<size_t>(c)] = offset_bits;
        offset_bits += (bits + 7) / 8 * 8;
        payload_bits += bits;
    }
    h.payload_bits = payload_bits;
    const uint64_t payload_bytes = offset_bits / 8;

    // 4. header + CRC, rồi vùng payload (khởi tạo 0)
    std::vector<uint8_t> header = serialize_header(h);
    out.assign(header.size() + static_cast<size_t>(payload_bytes), 0);
    std::copy(header.begin(), header.end(), out.begin());

    // 5. ghi bit, MSB trước; mỗi chunk bắt đầu ở ranh giới byte
    uint8_t* payload = out.data() + header.size();
    for (uint64_t c = 0; c < num_chunks; ++c) {
        const uint64_t begin = c * chunk, end = std::min<uint64_t>(n, begin + chunk);
        uint8_t* p = payload + h.chunk_bit_offset[static_cast<size_t>(c)] / 8;
        uint64_t acc = 0;                 // bộ đệm bit; chỉ nbits bit thấp là bit chưa ghi
        int nbits = 0;
        for (uint64_t i = begin; i < end; ++i) {
            const uint8_t b = in[static_cast<size_t>(i)];
            acc = (acc << len[b]) | cc.code[b];
            nbits += len[b];
            while (nbits >= 8) { *p++ = static_cast<uint8_t>(acc >> (nbits - 8)); nbits -= 8; }
        }
        if (nbits > 0) *p++ = static_cast<uint8_t>(acc << (8 - nbits));   // bit dư: đệm 0 cho tròn byte
    }
}

// =============================================================== GIẢI NÉN (T1-06)
namespace {

// Bảng giải mã chuẩn tắc đọc từng bit. Sẽ được thay bằng bảng tra 2^15 phần tử ở T1-17 để nhanh hơn.
struct CanonDecoder {
    int maxlen = 0;
    uint32_t first[17] = {0};   // mã đầu tiên của mỗi độ dài
    uint32_t count[17] = {0};   // số ký hiệu mỗi độ dài
    int base[17] = {0};         // chỉ số trong `sorted` của ký hiệu đầu tiên mỗi độ dài
    std::vector<uint8_t> sorted;

    explicit CanonDecoder(const std::array<uint8_t, 256>& len) {
        for (int s = 0; s < 256; ++s) if (len[static_cast<size_t>(s)]) { ++count[len[static_cast<size_t>(s)]]; maxlen = std::max<int>(maxlen, len[static_cast<size_t>(s)]); }
        for (int l = 1; l <= maxlen; ++l) {
            first[l] = (first[l - 1] + count[l - 1]) << 1;
            base[l] = base[l - 1] + static_cast<int>(count[l - 1]);
        }
        for (int l = 1; l <= maxlen; ++l)                                   // ký hiệu sắp theo (độ dài, giá trị byte)
            for (int s = 0; s < 256; ++s) if (len[static_cast<size_t>(s)] == l) sorted.push_back(static_cast<uint8_t>(s));
    }
};

} // namespace

void decompress_seq(const std::vector<uint8_t>& in, const Options&, std::vector<uint8_t>& out, PhaseTimes& t) {
    Header h;
    const size_t hdr = parse_header(in.data(), in.size(), h);     // ném lỗi rõ ràng nếu file hỏng (Q13)

    ScopedTimer st(t.decode);
    out.assign(static_cast<size_t>(h.original_size), 0);
    if (h.original_size == 0) {
        if (in.size() != hdr) throw std::runtime_error("file nén không hợp lệ: file rỗng nhưng còn payload thừa");
        return;
    }

    const uint8_t* payload = in.data() + hdr;
    const uint64_t payload_bits_avail = static_cast<uint64_t>(in.size() - hdr) * 8;
    CanonDecoder dec(h.code_len);

    for (uint64_t c = 0; c < h.num_chunks; ++c) {
        const uint64_t out_begin = c * h.chunk_size;
        const uint64_t out_end = std::min<uint64_t>(h.original_size, out_begin + h.chunk_size);
        // vùng bit của chunk kết thúc ở offset chunk kế (hoặc hết payload với chunk cuối): không được đọc vượt
        const uint64_t limit = (c + 1 < h.num_chunks) ? h.chunk_bit_offset[static_cast<size_t>(c + 1)] : payload_bits_avail;
        uint64_t pos = h.chunk_bit_offset[static_cast<size_t>(c)];

        for (uint64_t k = out_begin; k < out_end; ++k) {
            uint32_t code = 0;
            int l = 1;
            for (;; ++l) {
                if (l > dec.maxlen) throw std::runtime_error("file nén không hợp lệ: gặp mã không có trong bảng");
                if (pos >= limit) throw std::runtime_error("file nén không hợp lệ: hết dữ liệu khi giải mã chunk " + std::to_string(c));
                const uint32_t bit = (payload[pos >> 3] >> (7 - (pos & 7))) & 1u;
                ++pos;
                code = (code << 1) | bit;
                if (code - dec.first[l] < dec.count[l]) break;       // hiệu không dấu: nhỏ hơn count nghĩa là code nằm trong [first, first+count)
            }
            out[static_cast<size_t>(k)] = dec.sorted[static_cast<size_t>(dec.base[l] + static_cast<int>(code - dec.first[l]))];
        }
        // bit đệm cuối chunk (chế độ pad): tối đa 7 bit và phải bằng 0
        if (limit - pos >= 8) throw std::runtime_error("file nén không hợp lệ: thừa dữ liệu cuối chunk " + std::to_string(c));
        for (; pos < limit; ++pos) {
            if ((payload[pos >> 3] >> (7 - (pos & 7))) & 1u)
                throw std::runtime_error("file nén không hợp lệ: bit đệm cuối chunk " + std::to_string(c) + " khác 0");
        }
    }
}

} // namespace huf
