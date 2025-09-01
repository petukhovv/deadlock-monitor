#include <iostream>
#include <mutex>
#include <thread>

using namespace std;

mutex myMutex1, myMutex2;

void foo()
{
    lock_guard<mutex> g1(myMutex1);
    lock_guard<mutex> g2(myMutex2);
}

void bar()
{
    lock_guard<mutex> g1(myMutex1);
    lock_guard<mutex> g2(myMutex2);
}

int main()
{
    thread t1(foo);
    thread t2(bar);

    t1.join();
    t2.join();

    return 0;
}