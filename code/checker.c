#include <stdio.h>
#include <stdlib.h>
#include <math.h>

void entry(const float input[1][8], float output[1][4]);

const float lower[8] = {
    -0.058966294732262704f,
    0.1356072030399541f,
    0.4852362237308721f,
    -0.0808465498751104f,
    -0.07067394606800875f,
    -0.18889181992070875f,
    -0.0643927969600459f,
    -0.0643927969600459f};

const float upper[8] = {
    0.06981929918782911f,
    0.2643927969600459f,
    0.614021817650964f,
    0.04793904404498141f,
    0.05811164785208306f,
    -0.060106226000616936f,
    0.0643927969600459f,
    0.0643927969600459f};

int main(int argc, char *argv[])
{
  float input[1][8];
  float output[1][4];

  if (argc != 9)
  {
    printf("ERROR: Expected 8 inputs\n");
    return 1;
  }

  for (int i = 0; i < 8; i++)
  {
    char *end;
    input[0][i] = strtof(argv[i + 1], &end);

    if (end == argv[i + 1] || *end != '\0' ||
        !isfinite(input[0][i]) ||
        input[0][i] < lower[i] ||
        input[0][i] > upper[i])
    {
      printf("INVALID INPUT\n");
      return 1;
    }
  }

  entry(input, output);

  printf("Output 0: %.9g\n", output[0][0]);
  printf("Output 1: %.9g\n", output[0][1]);
  printf("Output 2: %.9g\n", output[0][2]);
  printf("Output 3: %.9g\n", output[0][3]);

  if (output[0][3] <= output[0][0])
  {
    printf("VIOLATION\n");
  }
  else
  {
    printf("NO VIOLATION\n");
  }

  return 0;
}