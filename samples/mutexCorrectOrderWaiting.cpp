#include <iostream>
#include <mutex>
#include <thread>
#include <chrono>

using namespace std;

mutex myMutex11, myMutex12;

void th1(int i)
{
    lock_guard<mutex> g1(myMutex11);
    std::this_thread::sleep_for(std::chrono::milliseconds(6000));
    lock_guard<mutex> g2(myMutex12);
    cout << " " << i << " ";
}

void th2(int i)
{
    lock_guard<mutex> g1(myMutex11);
    std::this_thread::sleep_for(std::chrono::milliseconds(6000));
    lock_guard<mutex> g2(myMutex12);
    cout << " " << i << " ";
}

int main()
{
    thread t1(th1, 1);
    thread t2(th2, 2);

    t1.join();
    t2.join();

    return 0;
}