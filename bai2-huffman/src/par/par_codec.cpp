#include "par/par_codec.hpp"
#include "par/decode.hpp"
#include "par/encode.hpp"
#include "par/histogram.hpp"
#include "par/offsets.hpp"

#include <algorithm>
#include <numeric>
#include <stdexcept>

namespace huf {
void compress_par(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t) {
    if (opt.chunk == 0) throw std::invalid_argument("chunk_size phải lớn hơn 0");
    if (opt.boundary != "pad") throw std::invalid_argument("compress_par: chỉ hỗ trợ --boundary pad");

    Freq frequencies;
    {
        ScopedTimer hist(t.hist);
        frequencies = histogram_local(in.data(), in.size(), opt.threads);
    }
    CanonicalCode codes;
    {
        ScopedTimer tree(t.tree);
        codes = assign_canonical(build_code_lengths(frequencies, kMaxCodeLen));
    }

    ScopedTimer encode(t.encode);
    const auto sizes = chunk_bit_sizes(in.data(), in.size(), opt.chunk, codes.len, opt.threads, opt.schedule);
    Header header;
    header.original_size = in.size();
    header.chunk_size = opt.chunk;
    header.num_chunks = sizes.size();
    header.code_len = codes.len;
    header.max_code_len = *std::max_element(codes.len.begin(), codes.len.end());

    uint64_t padded_bits = 0;
    header.chunk_bit_offset = exclusive_prefix_sum(sizes, true, padded_bits);
    // Tổng có đệm đã được kiểm tràn, nên tổng bit hữu ích cũng vừa trong 64 bit.
    header.payload_bits = std::accumulate(sizes.begin(), sizes.end(), uint64_t{0});

    std::vector<uint8_t> payload;
    encode_chunks(in.data(), in.size(), opt, codes, header.chunk_bit_offset, payload);
    if (payload.size() != padded_bits / 8) {
        throw std::logic_error("compress_par: kích thước payload không khớp offset");
    }
    auto compressed = serialize_header(header);
    compressed.insert(compressed.end(), payload.begin(), payload.end());
    out.swap(compressed);
}
void decompress_par(const std::vector<uint8_t>& in, const Options& opt, std::vector<uint8_t>& out, PhaseTimes& t) {
    Header header;
    const auto header_size = parse_header(in.data(), in.size(), header);
    DecodeTable table;
    if (header.original_size != 0) {
        ScopedTimer tree(t.tree);
        table = build_decode_table(assign_canonical(header.code_len));
    }

    ScopedTimer decode(t.decode);
    decode_chunks(in.data() + header_size, in.size() - header_size, header, table, opt, out);
}
} // namespace huf
