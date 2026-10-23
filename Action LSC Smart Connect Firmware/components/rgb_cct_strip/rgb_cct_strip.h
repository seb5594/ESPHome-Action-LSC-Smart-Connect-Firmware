#pragma once

#include <memory>

#include "esphome/components/light/addressable_light.h"
#include "esphome/components/light/transformers.h"
#include "esphome/components/output/float_output.h"

namespace esphome::rgb_cct_strip {

enum class Channel : uint8_t { RED, GREEN, BLUE };

// One light on an addressable strip with cold and warm white LEDs, either on
// white ICs that alternate with the RGB ICs, or on two outputs of their own.
// Its pixels are the RGB ICs, the white LEDs follow the white tone.
class RgbCctStripLightOutput final : public light::AddressableLight {
 public:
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
  light::ESPColorView get_view_internal(int32_t index) const override;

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

  // The white ICs get their levels as they are: brightness and gamma are in
  // them already.
  light::ESPColorCorrection raw_{};
};

}  // namespace esphome::rgb_cct_strip
