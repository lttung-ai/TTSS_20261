// CLI chung (T1-08, TV1):  huffman <compress|decompress> --in F --out G [tùy chọn]
// Xem README.md mục "Dùng chương trình".
#include "options.hpp"
#include "timer.hpp"
#include "par/par_codec.hpp"
#include "seq/seq_codec.hpp"

#include <omp.h>

#include <charconv>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using namespace huf;

static void usage() {
    std::cerr <<
        "Dùng: huffman <compress|decompress> --in FILE --out FILE [--mode seq|par] [--threads N]\n"
        "              [--chunk BYTES] [--schedule static|dynamic] [--boundary pad] [--timing-csv FILE]\n";
}

template <typename Integer>
static bool parse_positive(const std::string& text, Integer& value) {
    const char* end = text.data() + text.size();
    const auto parsed = std::from_chars(text.data(), end, value);
    return parsed.ec == std::errc{} && parsed.ptr == end && value > 0;
}

static bool parse_args(int argc, char** argv, Options& o) {
    if (argc < 2) return false;
    std::string cmd = argv[1];
    if (cmd == "compress") o.compress = true;
    else if (cmd == "decompress") o.compress = false;
    else return false;
    for (int i = 2; i < argc; ++i) {
        std::string a = argv[i];
        auto next = [&](std::string& dst) { if (i + 1 >= argc) return false; dst = argv[++i]; return true; };
        std::string v;
        if (a == "--in") { if (!next(o.in_path)) return false; }
        else if (a == "--out") { if (!next(o.out_path)) return false; }
        else if (a == "--timing-csv") { if (!next(o.timing_csv)) return false; }
        else if (a == "--mode") {
            if (!next(v)) return false;
            if (v == "seq") o.par = false; else if (v == "par") o.par = true; else return false;
        } else if (a == "--threads") {
            if (!next(v) || !parse_positive(v, o.threads)) return false;
        } else if (a == "--chunk") {
            if (!next(v) || !parse_positive(v, o.chunk)) return false;
        } else if (a == "--schedule") {
            if (!next(o.schedule) || (o.schedule != "static" && o.schedule != "dynamic")) return false;
        } else if (a == "--boundary") {
            if (!next(o.boundary) || o.boundary != "pad") return false;
        } else return false;
    }
    return !o.in_path.empty() && !o.out_path.empty();
}

static std::vector<uint8_t> read_file(const std::string& path) {
    std::ifstream f(path, std::ios::binary | std::ios::ate);
    if (!f) throw std::runtime_error("không mở được file vào: " + path);
    std::streamsize n = f.tellg();
    f.seekg(0);
    std::vector<uint8_t> buf(static_cast<size_t>(n));
    if (n > 0 && !f.read(reinterpret_cast<char*>(buf.data()), n)) throw std::runtime_error("lỗi đọc file: " + path);
    return buf;
}

static void write_file(const std::string& path, const std::vector<uint8_t>& buf) {
    std::ofstream f(path, std::ios::binary | std::ios::trunc);
    if (!f) throw std::runtime_error("không mở được file ra: " + path);
    if (!buf.empty()) f.write(reinterpret_cast<const char*>(buf.data()), static_cast<std::streamsize>(buf.size()));
    if (!f) throw std::runtime_error("lỗi ghi file: " + path);
}

int main(int argc, char** argv) {
    Options opt;
    if (!parse_args(argc, argv, opt)) { usage(); return 2; }
    if (opt.par && opt.threads > 0) omp_set_num_threads(opt.threads);
    int used_threads = opt.par ? (opt.threads > 0 ? opt.threads : omp_get_max_threads()) : 1;

    try {
        PhaseTimes t;
        Stopwatch total;

        std::vector<uint8_t> in, out;
        { ScopedTimer st(t.io_read); in = read_file(opt.in_path); }

        if (opt.compress) (opt.par ? compress_par : compress_seq)(in, opt, out, t);
        else              (opt.par ? decompress_par : decompress_seq)(in, opt, out, t);

        { ScopedTimer st(t.io_write); write_file(opt.out_path, out); }
        t.total = total.seconds();

        if (!opt.timing_csv.empty()) {
            RunInfo r;
            r.mode = opt.par ? "par" : "seq"; r.schedule = opt.schedule; r.boundary = opt.boundary;
            r.op = opt.compress ? "compress" : "decompress";
            r.threads = used_threads; r.chunk = opt.chunk;
            r.input_bytes = in.size(); r.output_bytes = out.size();
            append_timing_csv(opt.timing_csv, r, t);
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "lỗi: " << e.what() << "\n";
        return 1;
    }
}
