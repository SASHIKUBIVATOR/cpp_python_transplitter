#include <iostream>
#include <vector>
#include <string>
#include <sstream>
#include <cmath>
#include <stdexcept>

std::vector<long long> range(long long start, long long stop, long long step) {
    std::vector<long long> out;
    if (step == 0) {
        throw std::runtime_error("range() step argument must not be zero");
    }
    if (step > 0) {
        for (long long i = start; i < stop; i += step) {
            out.push_back(i);
        }
    } else {
        for (long long i = start; i > stop; i += step) {
            out.push_back(i);
        }
    }
    return out;
}
std::vector<long long> range(long long stop) {
    return range(0, stop, 1);
}
std::vector<long long> range(long long start, long long stop) {
    return range(start, stop, 1);
}

template <typename T>
std::string str(const T& value) {
    std::ostringstream oss;
    oss << value;
    return oss.str();
}

auto fibonacci(auto n) {
    if (n <= 1) {
        return n;
    } else {
        return fibonacci(n - 1) + fibonacci(n - 2);
    }
}

void py_main() {
    for (auto i : range(10)) {
        std::cout << std::string("fib(") + str(i) + std::string(") = ") + str(fibonacci(i)) << std::endl;
    }
    return;
}

int main() {
    py_main();
    return 0;
}
