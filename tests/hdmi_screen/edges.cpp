// Runs the picture processing of components/hdmi_screen_receiver (screen_mapper.h)
// without hardware, for tests/test_hdmi_screen.py.
//
//   ./edges cells <count>                      the cells pixel 0..count-1 show
//   ./edges strip <left> <top> <right> <bottom> <from_right 0/1> <mirror 0/1>
//                                              the strip of a test picture
//   ./edges level <rrggbb> <level>             a colour at a sync level
//   ./edges tone                               the tone curve, 256 values
//   ./edges zones <rrggbb> <rrggbb> <mirror>   the nine zones of a picture whose left half has the
//                                              first colour and whose right half the second, its top
//                                              rows (0..4) white
//   ./edges map <rrggbb> <level>               strip pixel 0 and zone 0 of an evenly coloured picture
//
// The test picture: every cell holds its own position, red = column * 16,
// green = row * 16, blue = 0x80.

#include <cstdio>
#include <cstdlib>
#include <cstring>

#include "screen_mapper.h"

using namespace esphome::hdmi_screen_receiver;

int main(int argc, char **argv) {
  if (argc > 2 && std::strcmp(argv[1], "cells") == 0) {
    const size_t count = std::atoi(argv[2]);
    for (size_t i = 0; i < count; i++)
      std::printf("%u ", cell_of(i, count));
    std::printf("\n");
    return 0;
  }
  if (argc > 7 && std::strcmp(argv[1], "strip") == 0) {
    uint8_t frame[FRAME_SIZE];
    for (size_t row = 0; row < GRID; row++) {
      for (size_t column = 0; column < GRID; column++) {
        uint8_t *rgb = frame + (row * GRID + column) * 3;
        rgb[0] = column * 16;
        rgb[1] = row * 16;
        rgb[2] = 0x80;
      }
    }
    ScreenLayout layout;
    layout.left = std::atoi(argv[2]);
    layout.top = std::atoi(argv[3]);
    layout.right = std::atoi(argv[4]);
    layout.bottom = std::atoi(argv[5]);
    layout.from_right = std::atoi(argv[6]) != 0;
    layout.mirror = std::atoi(argv[7]) != 0;
    std::vector<uint32_t> colours;
    edge_colours(frame, layout, colours);

    // Each pixel as column,row of the cell it shows.
    for (uint32_t colour : colours)
      std::printf("%u,%u ", unsigned((colour >> 16) & 0xFF) / 16, unsigned((colour >> 8) & 0xFF) / 16);
    std::printf("\n");
    return 0;
  }
  if (argc > 1 && std::strcmp(argv[1], "tone") == 0) {
    const ToneCurve tone;
    for (int value = 0; value < 256; value++)
      std::printf("%u ", tone(uint8_t(value)));
    std::printf("\n");
    return 0;
  }
  if (argc > 4 && std::strcmp(argv[1], "zones") == 0) {
    const uint32_t left = std::strtoul(argv[2], nullptr, 16), right = std::strtoul(argv[3], nullptr, 16);
    uint8_t frame[FRAME_SIZE];
    for (size_t row = 0; row < GRID; row++) {
      for (size_t column = 0; column < GRID; column++) {
        const uint32_t colour = row < 5 ? 0xFFFFFF : column < GRID / 2 ? left : right;
        uint8_t *rgb = frame + (row * GRID + column) * 3;
        rgb[0] = colour >> 16;
        rgb[1] = colour >> 8;
        rgb[2] = colour;
      }
    }
    ScreenLayout layout;
    layout.mirror = std::atoi(argv[4]) != 0;
    for (uint32_t zone : picture_zones(frame, layout))
      std::printf("%06x ", unsigned(zone));
    std::printf("\n");
    return 0;
  }
  if (argc > 3 && std::strcmp(argv[1], "map") == 0) {
    const uint32_t colour = std::strtoul(argv[2], nullptr, 16);
    uint8_t frame[FRAME_SIZE];
    for (size_t i = 0; i < FRAME_SIZE; i += 3) {
      frame[i] = colour >> 16;
      frame[i + 1] = colour >> 8;
      frame[i + 2] = colour;
    }
    ScreenMapper mapper;
    mapper.level = std::atoi(argv[3]);
    const int pixel = mapper.strip(frame)[0];
    std::printf("%06x %06x\n", unsigned(pixel), unsigned(mapper.zones(frame)[0]));
    return 0;
  }
  if (argc > 3 && std::strcmp(argv[1], "level") == 0) {
    std::printf("%06x\n", unsigned(apply_level(std::strtoul(argv[2], nullptr, 16), std::atoi(argv[3]))));
    return 0;
  }
  return 2;
}
