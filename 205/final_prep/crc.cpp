#include <stdio.h>
#include <string>
#include <vector>
#include <math.h>
using namespace std;

int str_to_dec(string in) {
  int len = in.size();
  int output = 0;
  for (int i = 0; i < len; i++) {
    bool val = in[i] == '1';
    output |= (val << i);
  }
  return output;
}

char *crc(string data, string key) {
  int data_len = data.size();
  int key_len = key.size();
  int total_len = data_len + key_len - 1;
  char *output = new char[total_len];
  for (int i = 0; i < total_len; i++) {
    output[i] = '0';
  }
  
  memcpy(output, data.c_str(), data_len);
  for (int i = 0; i < total_len; i++) {
    if (output[i] == '1') {
      for (int j = 0; j < key_len; j++) {
        if (i + j < total_len) {
          output[i + j] = output[i + j] != key[j] ? '1' : '0';
        }
      }
    }
  }

  return output;
}

int main() {
  string bin_str = "11011011";
  string generator = "1001";
  char *result = crc(bin_str, generator);
  //int result = str_to_dec(bin_str);
  printf("%s\n", result);
  return 1;
}
