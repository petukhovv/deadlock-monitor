#include <stdexcept>

int main()
{
    throw std::invalid_argument( "received negative value" );
    return 0;
}