#include "par/par_codec.hpp"
#include "par/decode.hpp"
#include <stdexcept>

namespace huf {
void compress_par(const std::vector<uint8_t>&, const Options&, std::vector<uint8_t>&, PhaseTimes&) {
    throw std::runtime_error("compress_par: chưa cài đặt");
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
