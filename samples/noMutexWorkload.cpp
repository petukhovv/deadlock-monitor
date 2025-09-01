#include <cmath>

int main()
{
    int j = 100;
    for (int i = 1; i < 500000000; i++) {
        j = sin(j) * log(i);
    }
    return 0;
}