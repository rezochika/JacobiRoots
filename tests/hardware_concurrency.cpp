// Independent same-runtime oracle: deliberately does not include main.cpp or its -j default expression.
#include <iostream>
#include <thread>

int main() {
    std::cout << std::thread::hardware_concurrency() << '\n';
}
