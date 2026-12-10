#include "common/canonical.hpp"

#include <algorithm>
#include <queue>
#include <vector>

namespace huf {

// ---------------------------------------------------------------- T1-05 / bước 1: đếm tần suất
Freq count_frequencies_seq(const uint8_t* data, uint64_t n) {
    Freq f{};
    for (uint64_t i = 0; i < n; ++i) f[data[i]]++;
    return f;
}

namespace {

struct Node {
    uint64_t w;     // tổng tần suất của cây con
    int minsym;     // giá trị byte nhỏ nhất trong cây con (dùng để phá hòa, xem spec mục 4)
    int parent;     // chỉ số nút cha, -1 nếu là gốc
};

// Dựng cây Huffman từ tần suất f của các ký hiệu trong syms (>= 2 ký hiệu); trả độ sâu từng ký hiệu.
CodeLens depths_from_tree(const Freq& f, const std::vector<int>& syms, int& max_depth) {
    std::vector<Node> nodes;
    nodes.reserve(2 * syms.size());
    for (int s : syms) nodes.push_back({f[static_cast<size_t>(s)], s, -1});   // nút lá: chỉ số i ứng với syms[i]

    // Ưu tiên nút có tần suất nhỏ hơn; bằng nhau thì minsym nhỏ hơn (minsym của các cây con khác nhau luôn khác nhau
    // nên thứ tự hoàn toàn xác định -> cùng đầu vào luôn cho cùng độ dài mã).
    auto later = [&nodes](int a, int b) {
        if (nodes[static_cast<size_t>(a)].w != nodes[static_cast<size_t>(b)].w)
            return nodes[static_cast<size_t>(a)].w > nodes[static_cast<size_t>(b)].w;
        return nodes[static_cast<size_t>(a)].minsym > nodes[static_cast<size_t>(b)].minsym;
    };
    std::priority_queue<int, std::vector<int>, decltype(later)> pq(later);
    for (size_t i = 0; i < syms.size(); ++i) pq.push(static_cast<int>(i));

    while (pq.size() > 1) {                      // luôn gộp 2 nút nhỏ nhất
        int a = pq.top(); pq.pop();
        int b = pq.top(); pq.pop();
        int id = static_cast<int>(nodes.size());
        nodes.push_back({nodes[static_cast<size_t>(a)].w + nodes[static_cast<size_t>(b)].w,
                         std::min(nodes[static_cast<size_t>(a)].minsym, nodes[static_cast<size_t>(b)].minsym), -1});
        nodes[static_cast<size_t>(a)].parent = id;
        nodes[static_cast<size_t>(b)].parent = id;
        pq.push(id);
    }

    CodeLens depth{};
    max_depth = 0;
    for (size_t i = 0; i < syms.size(); ++i) {   // độ sâu của lá = số bước đi lên tới gốc
        int d = 0;
        for (int p = nodes[i].parent; p != -1; p = nodes[static_cast<size_t>(p)].parent) ++d;
        depth[static_cast<size_t>(syms[i])] = static_cast<uint8_t>(d);
        max_depth = std::max(max_depth, d);
    }
    return depth;
}

} // namespace

// ---------------------------------------------------------------- T1-05 / bước 2: độ dài mã có giới hạn
CodeLens build_code_lengths(const Freq& freq, int max_len) {
    CodeLens len{};
    std::vector<int> syms;
    for (int s = 0; s < 256; ++s) if (freq[static_cast<size_t>(s)] > 0) syms.push_back(s);

    if (syms.empty()) return len;                                   // không có ký hiệu: mọi độ dài bằng 0
    if (syms.size() == 1) { len[static_cast<size_t>(syms[0])] = 1; return len; }   // một ký hiệu: mã dài 1 bit

    Freq f = freq;                                                  // bản sao để thu nhỏ khi cây quá sâu
    for (;;) {
        int max_depth = 0;
        CodeLens cur = depths_from_tree(f, syms, max_depth);
        if (max_depth <= max_len) return cur;
        // Cây sâu hơn giới hạn (spec mục 4): thu nhỏ tần suất f <- 1 + f/2 rồi dựng lại (phương pháp của bzip2).
        // Cây mới cân bằng hơn; lặp đến khi vừa. Histogram gốc không đổi.
        for (int s : syms) f[static_cast<size_t>(s)] = 1 + f[static_cast<size_t>(s)] / 2;
    }
}

// ---------------------------------------------------------------- T1-05 / bước 3: gán mã chuẩn tắc
CanonicalCode assign_canonical(const CodeLens& len) {
    CanonicalCode cc;
    cc.len = len;

    std::vector<int> order;                                         // ký hiệu có mã, sắp theo (độ dài, giá trị byte)
    for (int s = 0; s < 256; ++s) if (len[static_cast<size_t>(s)] > 0) order.push_back(s);
    std::sort(order.begin(), order.end(), [&len](int a, int b) {
        if (len[static_cast<size_t>(a)] != len[static_cast<size_t>(b)]) return len[static_cast<size_t>(a)] < len[static_cast<size_t>(b)];
        return a < b;
    });

    uint32_t code = 0;
    int prev_len = 0;
    for (size_t i = 0; i < order.size(); ++i) {
        const int s = order[i];
        const int l = len[static_cast<size_t>(s)];
        if (i == 0) code = 0;                                       // ký hiệu đầu tiên: mã toàn 0
        else code = (code + 1) << (l - prev_len);                   // mã kế = (mã trước + 1) dịch trái theo hiệu độ dài
        cc.code[static_cast<size_t>(s)] = code;
        prev_len = l;
    }
    return cc;
}

} // namespace huf
