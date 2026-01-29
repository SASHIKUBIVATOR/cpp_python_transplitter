#include <iostream>
#include <vector>
#include <string>
#include <sstream>
#include <cmath>
#include <stdexcept>

template <typename T>
std::string str(const T& value) {
    std::ostringstream oss;
    oss << value;
    return oss.str();
}

auto add(auto a, auto b) {
    return a + b;
}

auto subtract(auto a, auto b) {
    return a - b;
}

auto multiply(auto a, auto b) {
    return a * b;
}

auto divide(auto a, auto b) {
    return a / b;
}

void py_main() {
    auto x = 10;
    auto y = 5;
    std::cout << str(x) + std::string(" + ") + str(y) + std::string(" = ") + str(add(x, y)) << std::endl;
    std::cout << str(x) + std::string(" - ") + str(y) + std::string(" = ") + str(subtract(x, y)) << std::endl;
    std::cout << str(x) + std::string(" * ") + str(y) + std::string(" = ") + str(multiply(x, y)) << std::endl;
    std::cout << str(x) + std::string(" / ") + str(y) + std::string(" = ") + str(divide(x, y)) << std::endl;
    return;
}

int main() {
    py_main();
    return 0;
}
