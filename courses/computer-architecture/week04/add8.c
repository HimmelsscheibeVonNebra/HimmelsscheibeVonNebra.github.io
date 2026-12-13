#include <stdio.h>

static int signed_value(unsigned int bits)
{
    return bits < 128u ? (int)bits : (int)bits - 256;
}

static void print_bits(unsigned int bits)
{
    for (int bit = 7; bit >= 0; --bit) {
        putchar((bits & (1u << bit)) ? '1' : '0');
    }
}

static void print_sum(unsigned int left, unsigned int right)
{
    unsigned int full_sum = left + right;
    unsigned int result = full_sum & 255u;
    int signed_sum = signed_value(left) + signed_value(right);
    int overflow = signed_sum < -128 || signed_sum > 127;

    printf("%3u + %3u = ", left, right);
    print_bits(result);
    printf("  unsigned=%3u signed=%4d carry=%u overflow=%d\n",
           result, signed_value(result), full_sum >> 8, overflow);
}

int main(void)
{
    print_sum(127, 1);
    print_sum(255, 1);
    print_sum(128, 128);
    print_sum(42, 17);
    return 0;
}
