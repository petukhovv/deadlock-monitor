#include <iostream>
#include <mutex>
#include <thread>
#include <string.h>

using namespace std;

mutex myMutex1, myMutex2;

void th1()
{
    lock_guard<mutex> g1(myMutex1);
    std::this_thread::sleep_for(std::chrono::milliseconds(5000));
    lock_guard<mutex> g2(myMutex2);
}

void th2(bool isCorrectOrder)
{
    if (isCorrectOrder) {
        lock_guard<mutex> g1(myMutex1);
        std::this_thread::sleep_for(std::chrono::milliseconds(10000));
        lock_guard<mutex> g2(myMutex2);
    } else {
        lock_guard<mutex> g2(myMutex2);
        std::this_thread::sleep_for(std::chrono::milliseconds(10000));
        lock_guard<mutex> g1(myMutex1);
    }
}

int main(int argc, const char * argv[])
{
    bool isCorrectOrder = strcmp(argv[1], "with-deadlock") != 0;
    thread t1(th1);
    thread t2(th2, isCorrectOrder);

    t1.join();
    t2.join();

    return 0;
}