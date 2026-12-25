#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <vector>

namespace esphome::hdmi_screen_receiver {

// The picture the ESP32 of the HDMI Sync Box sends: 16 x 16 cells, row by
// row from the top left, three bytes red, green, blue each.
static constexpr size_t GRID = 16;
static constexpr size_t FRAME_SIZE = GRID * GRID * 3;

// Where the strip sits behind the TV (lib/light/tv_backlight/layout.yaml)
// and which rows and columns of the picture its sides show.
struct ScreenLayout {
  // Segments per side.
  uint16_t left{7};
  uint16_t top{14};
  uint16_t right{7};
  uint16_t bottom{0};

  // The strip starts at the right (else at the left) and runs up the near
  // side, along the top, down the far side and back along the bottom.
  bool from_right{false};

  // The rows and columns the sides show, counted from 0 at the top left.
  // The original firmware: rows 1 and 14, columns 1 and 14 (its app counts
  // from 1: zones 2 and 15). Outside them sit black bars and the edge of the
  // picture, the zones of the wall washers leave them out as well.
  uint8_t top_row{1};
  uint8_t bottom_row{14};
  uint8_t left_column{1};
  uint8_t right_column{14};

  // Left and right of the picture swapped.
  bool mirror{false};
};

// The nine zones for lights next to the TV, in the order of
// components/tv_zone_receiver: left, centre, right, each bottom, middle, top.
// The centre's middle zone is the whole picture.
using ScreenZones = std::array<uint32_t, 9>;

// The cell along a line of 16 that pixel `index` of `count` shows: the one
// under its middle, as the original firmware samples (function 0x598fc).
inline uint8_t cell_of(size_t index, size_t count) {
  const float middle = static_cast<float>(2 * index + 1) * static_cast<float>(GRID) / static_cast<float>(2 * count);
  const int cell = static_cast<int>(std::ceil(middle)) - 1;
  return static_cast<uint8_t>(std::max(0, std::min(static_cast<int>(GRID) - 1, cell)));
}

// The tone curve of the original firmware, the same for red, green and blue
// (function 0x5d3f4 with its defaults gamma 0.6 and scale 0.9): darker mid
// tones, at most 90 %. Dark noise of the picture stays dark this way instead
// of turning into a colour once the sync level brightens the picture.
class ToneCurve {
 public:
  explicit ToneCurve(float gamma = 0.6f, float scale = 0.9f) {
    const float top = std::floor(scale * 256.0f);
    for (size_t value = 0; value < this->table_.size(); value++) {
      const float level = std::pow((value * scale + 0.5f) / top, 1.0f / gamma) * top - 0.5f;
      const int out = std::max(0, std::min(255, static_cast<int>(level)));

      // Nothing but black itself becomes black.
      this->table_[value] = static_cast<uint8_t>(out == 0 && value >= 2 ? 1 : out);
    }
  }

  uint8_t operator()(uint8_t value) const { return this->table_[value]; }

  uint32_t operator()(uint32_t colour) const {
    return (uint32_t((*this)(uint8_t(colour >> 16))) << 16) | (uint32_t((*this)(uint8_t(colour >> 8))) << 8) |
           (*this)(uint8_t(colour));
  }

 private:
  std::array<uint8_t, 256> table_{};
};

// Brightness levels of the original firmware ("sync level" strong, medium,
// weak): every cell three times as bright, at most this share of full.
static constexpr uint8_t LEVEL_GAIN = 3;
static constexpr float LEVEL_CEILINGS[3] = {1.0f, 0.5f, 0.2f};

// A colour at a brightness level (0 strong, 1 medium, 2 weak): brighter by
// LEVEL_GAIN, the brightest channel at most at the level's ceiling, the hue
// as it was.
inline uint32_t apply_level(uint32_t colour, uint8_t level) {
  const uint8_t r = colour >> 16, g = colour >> 8, b = colour;
  const uint8_t brightest = std::max({r, g, b});
  if (brightest == 0)
    return 0;
  const float ceiling = LEVEL_CEILINGS[std::min<uint8_t>(level, 2)] * 255.0f;
  const float target = std::min(static_cast<float>(brightest) * LEVEL_GAIN, ceiling);
  const float scale = target / static_cast<float>(brightest);
  auto channel = [scale](uint8_t value) {
    return static_cast<uint32_t>(std::min(255.0f, static_cast<float>(value) * scale + 0.5f));
  };
  return (channel(r) << 16) | (channel(g) << 8) | channel(b);
}

// The colour (0x00RRGGBB) of every pixel of the strip, in strip order.
inline void edge_colours(const uint8_t *frame, const ScreenLayout &layout, std::vector<uint32_t> &colours) {
  auto limit = [](uint8_t line) { return std::min<uint8_t>(line, GRID - 1); };
  const uint8_t top = limit(layout.top_row), bottom = limit(layout.bottom_row);
  const uint8_t left = limit(layout.left_column), right = limit(layout.right_column);

  auto cell = [&](uint8_t column, uint8_t row) {
    if (layout.mirror)
      column = GRID - 1 - column;
    const uint8_t *rgb = frame + (row * GRID + column) * 3;
    return (uint32_t(rgb[0]) << 16) | (uint32_t(rgb[1]) << 8) | rgb[2];
  };

  // One side: `count` pixels along a column (vertical) or a row, from the
  // first cell to the last or the other way round.
  auto side = [&](uint16_t count, bool vertical, uint8_t line, bool reverse) {
    for (uint16_t i = 0; i < count; i++) {
      const uint8_t position = cell_of(reverse ? count - 1 - i : i, count);
      colours.push_back(vertical ? cell(line, position) : cell(position, line));
    }
  };

  colours.clear();
  colours.reserve(layout.left + layout.top + layout.right + layout.bottom);
  if (layout.from_right) {
    side(layout.right, true, right, true);
    side(layout.top, false, top, true);
    side(layout.left, true, left, false);
    side(layout.bottom, false, bottom, false);
  } else {
    side(layout.left, true, left, true);
    side(layout.top, false, top, false);
    side(layout.right, true, right, false);
    side(layout.bottom, false, bottom, true);
  }
}

// Average colour of the cells in columns [left, right] and rows [top,
// bottom] of the picture (as the viewer sees it, so after the mirror).
inline uint32_t region_colour(const uint8_t *frame, bool mirror, uint8_t left, uint8_t right, uint8_t top,
                              uint8_t bottom) {
  uint32_t sum[3] = {0, 0, 0}, cells = 0;
  for (uint8_t row = top; row <= bottom; row++) {
    for (uint8_t column = left; column <= right; column++) {
      const uint8_t source = mirror ? GRID - 1 - column : column;
      const uint8_t *rgb = frame + (row * GRID + source) * 3;
      for (int channel = 0; channel < 3; channel++)
        sum[channel] += rgb[channel];
      cells++;
    }
  }
  if (cells == 0)
    return 0;
  return ((sum[0] / cells) << 16) | ((sum[1] / cells) << 8) | (sum[2] / cells);
}

// The nine zones of the picture for lights next to the TV. The picture
// between the rows and columns of the layout (without black bars and the
// edge) is cut into a quarter on the left, a quarter on the right and the
// half between them, each from the bottom up in thirds. A light left of the
// TV this way shows what goes on in the left part of the picture, not the
// colour of a single column.
inline ScreenZones picture_zones(const uint8_t *frame, const ScreenLayout &layout) {
  const uint8_t top = std::min<uint8_t>(layout.top_row, GRID - 1);
  const uint8_t bottom = std::max<uint8_t>(top, std::min<uint8_t>(layout.bottom_row, GRID - 1));
  const uint8_t left = std::min<uint8_t>(layout.left_column, GRID - 1);
  const uint8_t right = std::max<uint8_t>(left, std::min<uint8_t>(layout.right_column, GRID - 1));

  const uint8_t width = right - left + 1, height = bottom - top + 1;
  const uint8_t quarter = std::max<uint8_t>(1, width / 4);
  const uint8_t columns[3][2] = {{left, uint8_t(left + quarter - 1)},
                                 {uint8_t(left + quarter), uint8_t(right - quarter)},
                                 {uint8_t(right - quarter + 1), right}};

  // Thirds from the bottom up: part 0 bottom, 1 middle, 2 top.
  auto rows = [&](int part, uint8_t &first, uint8_t &last) {
    first = bottom + 1 - height * (part + 1) / 3;
    last = bottom - height * part / 3;
  };

  ScreenZones zones{};
  for (int position = 0; position < 3; position++) {
    for (int part = 0; part < 3; part++) {
      uint8_t first, last;
      rows(part, first, last);
      uint8_t from = columns[position][0], to = columns[position][1];

      // The centre's middle zone is the whole picture.
      if (position == 1 && part == 1) {
        from = left;
        to = right;
        first = top;
        last = bottom;
      }
      zones[position * 3 + part] = region_colour(frame, layout.mirror, from, std::max(from, to), first, last);
    }
  }
  return zones;
}

// One picture in, the colours for the strip and the zones for the lights next
// to the TV out, both with the tone curve and the sync level of the original
// firmware. Keeps its buffers, nothing is allocated per picture.
class ScreenMapper {
 public:
  ScreenLayout layout;

  // 0 strong, 1 medium, 2 weak.
  uint8_t level{0};

  // The colours of the strip pixels (0x00RRGGBB), valid until the next call.
  const std::vector<int> &strip(const uint8_t *frame) {
    edge_colours(frame, this->layout, this->edges_);
    this->colours_.resize(this->edges_.size());
    for (size_t i = 0; i < this->edges_.size(); i++)
      this->colours_[i] = this->finish_(this->edges_[i]);
    return this->colours_;
  }

  ScreenZones zones(const uint8_t *frame) const {
    ScreenZones zones = picture_zones(frame, this->layout);
    for (uint32_t &zone : zones)
      zone = this->finish_(zone);
    return zones;
  }

 private:
  uint32_t finish_(uint32_t colour) const { return apply_level(this->tone_(colour), this->level); }

  ToneCurve tone_;
  std::vector<uint32_t> edges_;
  std::vector<int> colours_;
};

}  // namespace esphome::hdmi_screen_receiver
