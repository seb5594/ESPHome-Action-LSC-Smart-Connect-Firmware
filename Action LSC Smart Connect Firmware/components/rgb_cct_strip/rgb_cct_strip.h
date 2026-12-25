#pragma once

#include <memory>

#include "esphome/components/light/addressable_light.h"
#include "esphome/components/light/transformers.h"
#include "esphome/components/output/float_output.h"
#include "esphome/core/version.h"

namespace esphome::rgb_cct_strip {

enum class Channel : uint8_t { RED, GREEN, BLUE };

// One light on an addressable strip with cold and warm white LEDs, either on
// white ICs that alternate with the RGB ICs, or on two outputs of their own.
// Its pixels are the RGB ICs, the white LEDs follow the white tone.
class RgbCctStripLightOutput final : public light::AddressableLight {
 public:
#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  RgbCctStripLightOutput() { this->accessor_ = &this->pixel_accessor_; }
#endif

  void set_strip(light::LightState *strip) { this->strip_ = static_cast<light::AddressableLight *>(strip->get_output()); }
  void set_white_ics(bool white_first) {
    this->white_ics_ = true;
    this->white_first_ = white_first;
  }
  void set_white_outputs(output::FloatOutput *cold_white, output::FloatOutput *warm_white) {
    this->cold_white_output_ = cold_white;
    this->warm_white_output_ = warm_white;
  }
  void set_cold_white_channel(Channel channel) { this->cold_white_channel_ = channel; }
  void set_warm_white_channel(Channel channel) { this->warm_white_channel_ = channel; }
  void set_cold_white_temperature(float mireds) { this->cold_white_temperature_ = mireds; }
  void set_warm_white_temperature(float mireds) { this->warm_white_temperature_ = mireds; }
  void set_constant_brightness(bool constant_brightness) { this->constant_brightness_ = constant_brightness; }

  int32_t size() const override;
  void clear_effect_data() override { this->strip_->clear_effect_data(); }
  light::LightTraits get_traits() override;
  void update_state(light::LightState *state) override;
  void write_state(light::LightState *state) override;
  void dump_config() override;

  // AddressableLight fades pixel by pixel, which would light the RGB ICs in
  // white mode. The plain transition fades the light's values instead, and
  // update_state() paints every step.
  std::unique_ptr<light::LightTransformer> create_default_transition() override {
    return make_unique<light::LightTransitionTransformer>();
  }

 protected:
#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
  // Hands ESPHome the RGB ICs as pixels: stored in the strip, corrected by this light and not by the strip.
  class RgbIcAccessor final : public light::ESPColorAccessor {
   public:
    explicit RgbIcAccessor(const RgbCctStripLightOutput *parent) : parent_(parent) {}

    Color get(int32_t index) const override { return this->own_correction_().color_uncorrect(this->get_raw(index)); }
    Color get_raw(int32_t index) const override { return this->parent_->rgb_ic_(index).get_raw(); }
    uint8_t get_channel(int32_t index, uint8_t channel) const override {
      return this->own_correction_().color_uncorrect_channel(channel, this->get_channel_raw(index, channel));
    }
    uint8_t get_channel_raw(int32_t index, uint8_t channel) const override {
      return this->parent_->rgb_ic_(index).get_channel_raw(channel);
    }
    uint8_t get_effect_data(int32_t index) const override { return this->parent_->rgb_ic_(index).get_effect_data(); }

    void set(int32_t index, Color color) override {
      color.white = 0;  // the ICs have none, it must not count as the strongest channel
      this->set_raw(index, this->own_correction_().color_correct(color));
    }
    void set_raw(int32_t index, Color raw_color) override { this->parent_->rgb_ic_(index).set_raw(raw_color); }
    void set_channel(int32_t index, uint8_t channel, uint8_t value) override {
      this->set_channel_raw(index, channel, this->own_correction_().color_correct_channel(channel, value));
    }
    void set_channel_raw(int32_t index, uint8_t channel, uint8_t raw_value) override {
      this->parent_->rgb_ic_(index).set_channel_raw(channel, raw_value);
    }
    void set_effect_data(int32_t index, uint8_t value) override {
      this->parent_->rgb_ic_(index).set_effect_data(value);
    }

   protected:
    const light::ESPColorCorrection &own_correction_() const { return this->parent_->correction_; }

    const RgbCctStripLightOutput *const parent_;
  };
  RgbIcAccessor pixel_accessor_{this};
#else
  light::ESPColorView get_view_internal(int32_t index) const override;

  // The white ICs get their levels as they are: brightness and gamma are in them already.
  light::ESPColorCorrection raw_{};
#endif

  // The RGB IC behind a pixel of this light, as the strip has it.
  light::ESPColorView rgb_ic_(int32_t index) const {
    return (*this->strip_)[this->first_rgb_() + this->step_() * index];
  }

  // Index of the first RGB / white IC in the chain, every IC is RGB without
  // white ICs.
  int32_t first_rgb_() const { return this->white_ics_ && this->white_first_ ? 1 : 0; }
  int32_t first_white_() const { return this->white_first_ ? 0 : 1; }
  int32_t step_() const { return this->white_ics_ ? 2 : 1; }
  void set_whites_(float cold, float warm);

  light::AddressableLight *strip_{nullptr};
  bool white_ics_{false};
  bool white_first_{false};
  output::FloatOutput *cold_white_output_{nullptr};
  output::FloatOutput *warm_white_output_{nullptr};
  Channel cold_white_channel_{Channel::RED};
  Channel warm_white_channel_{Channel::GREEN};
  float cold_white_temperature_{153.0f};
  float warm_white_temperature_{370.0f};
  bool constant_brightness_{false};

  // What the white LEDs show right now, 0..1 with brightness and gamma in it.
  float cold_{0.0f};
  float warm_{0.0f};
};

}  // namespace esphome::rgb_cct_strip
