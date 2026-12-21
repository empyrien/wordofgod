// Enumerate intervals of eligible row counts for every possible first word.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>

struct Change {
    int length;
    unsigned bit;
    bool third;
};

void scan(const std::vector<int>& words, int book) {
    int size = static_cast<int>(words.size());
    for (int width = 4; width <= 12; ++width) {
        const int minimum_fixed = (width + 1) / 2;
        const unsigned full = (1U << width) - 1;
        // A residue keeps the earliest three distinct words on its column stride.
        std::array<std::array<int, 3>, 12> nearest;
        for (auto& column : nearest) column.fill(size);
        for (int first = size - 1; first >= 0; --first) {
            auto& current = nearest[first % width];
            auto previous = current;
            current[0] = first;
            int next = 1;
            for (int index : previous) {
                if (index < size && words[index] != words[first] && next < 3) {
                    current[next++] = index;
                }
            }
            while (next < 3) current[next++] = size;
            int limit = (size - first) / width;
            if (limit < 6) continue;

            unsigned fixed = full;
            unsigned variable = 0;
            std::array<Change, 24> changes;
            int count = 0;
            for (int slot = 0; slot < width; ++slot) {
                const auto& column = nearest[(first + slot) % width];
                unsigned bit = 1U << slot;
                int second = column[1] < size ? (column[1] - first - slot) / width + 1 : limit + 1;
                int third = column[2] < size ? (column[2] - first - slot) / width + 1 : limit + 1;
                if (second <= 6) fixed ^= bit;
                else if (second <= limit) changes[count++] = {second, bit, false};
                if (third <= 6) variable |= bit;
                else if (third <= limit) changes[count++] = {third, bit, true};
            }
            if (__builtin_popcount(fixed) < minimum_fixed) continue;
            std::sort(changes.begin(), changes.begin() + count, [](Change a, Change b) {
                return a.length < b.length;
            });
            int length = 6;
            for (int j = 0; ; ) {
                int stop = j == count ? limit + 1 : changes[j].length;
                if ((fixed | variable) == full && __builtin_popcount(variable) >= 2) {
                    std::cout << book << ' ' << width << ' ' << first << ' ' << fixed
                              << ' ' << length << ' ' << stop - 1 << '\n';
                }
                if (j == count) break;
                length = stop;
                do {
                    const auto& event = changes[j++];
                    if (event.third) variable |= event.bit;
                    else fixed ^= event.bit;
                } while (j < count && changes[j].length == length);
                if (__builtin_popcount(fixed) < minimum_fixed) break;
            }
        }
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int size;
    for (int book = 0; std::cin >> size; ++book) {
        if (size < 0) return 1;
        std::vector<int> words(size);
        for (int& word : words) if (!(std::cin >> word)) return 1;
        scan(words, book);
    }
    return std::cin.eof() ? 0 : 1;
}
