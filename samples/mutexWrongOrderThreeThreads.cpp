#include <iostream>
#include <mutex>
#include <thread>
#include <chrono>

using namespace std;

mutex myMutex1, myMutex2, myMutex3;

void th1()
{
    lock_guard<mutex> g1(myMutex1);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g2(myMutex2);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g3(myMutex3);
}

void th2()
{
    lock_guard<mutex> g3(myMutex3);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g1(myMutex1);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g2(myMutex2);
}

void th3()
{
    lock_guard<mutex> g2(myMutex2);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g3(myMutex3);
    std::this_thread::sleep_for(std::chrono::milliseconds(1000));
    lock_guard<mutex> g1(myMutex1);
}

int main()
{
    thread t1(th1);
    thread t2(th2);
    thread t3(th3);

    t1.join();
    t2.join();
    t3.join();

    return 0;
}