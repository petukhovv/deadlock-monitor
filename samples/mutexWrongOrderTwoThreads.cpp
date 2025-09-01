#include <iostream>
#include <mutex>
#include <thread>
#include <chrono>

using namespace std;

mutex myMutex, myMutex1, myMutex2;

void th1()
{
    lock_guard<mutex> g1(myMutex1);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g2(myMutex2);
}

void foo()
{
    myMutex2.lock();
}

void th2()
{
    foo();
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g1(myMutex1);
    myMutex2.unlock();
}

int main()
{
    thread t1(th1);
    thread t2(th2);

    t1.join();
    t2.join();

    return 0;
}