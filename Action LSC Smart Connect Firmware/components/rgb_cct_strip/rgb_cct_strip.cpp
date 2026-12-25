#include "rgb_cct_strip.h"

#include <algorithm>

#include "esphome/core/log.h"

namespace esphome::rgb_cct_strip {

static const char *const TAG = "rgb_cct_strip";

int32_t RgbCctStripLightOutput::size() const {
  // With white ICs every second IC, starting with the first RGB one.
  return (this->strip_->size() - this->first_rgb_() + this->step_() - 1) / this->step_();
}

light::LightTraits RgbCctStripLightOutput::get_traits() {
  auto traits = light::LightTraits();
  traits.set_supported_color_modes({light::ColorMode::RGB, light::ColorMode::COLOR_TEMPERATURE});
  traits.set_min_mireds(this->cold_white_temperature_);
  traits.set_max_mireds(this->warm_white_temperature_);
  return traits;
}

#if ESPHOME_VERSION_CODE < VERSION_CODE(2026, 11, 0)
light::ESPColorView RgbCctStripLightOutput::get_view_internal(int32_t index) const {
  auto view = this->rgb_ic_(index);
  view.raw_set_color_correction(&this->correction_);
  return view;
}
#endif

void RgbCctStripLightOutput::update_state(light::LightState *state) {
  // An effect paints the RGB ICs, white only shows without one.
  const bool white = !this->is_effect_active() && state->current_values.get_color_mode() == light::ColorMode::COLOR_TEMPERATURE;
  if (!white) {
    this->set_whites_(0.0f, 0.0f);
    AddressableLight::update_state(state);
    return;
  }

  // 0 = cold .. 1 = warm, brightness with gamma and the on/off state in it.
  float tone, brightness;
  state->current_values_as_ct(&tone, &brightness);
  float cold = 1.0f - tone;
  float warm = tone;
  if (!this->constant_brightness_) {
    // Both LEDs at full power in the middle, like ESPHome's cwww lights.
    const float strongest = std::max(cold, warm);
    cold /= strongest;
    warm /= strongest;
  }

  this->all() = Color::BLACK;
  this->set_whites_(cold * brightness, warm * brightness);
  this->schedule_show();
}

void RgbCctStripLightOutput::set_whites_(float cold, float warm) {
  if (cold == this->cold_ && warm == this->warm_)
    return;
  this->cold_ = cold;
  this->warm_ = warm;

  if (!this->white_ics_) {
    this->cold_white_output_->set_level(cold);
    this->warm_white_output_->set_level(warm);
    return;
  }

  uint8_t levels[3] = {0, 0, 0};
  levels[static_cast<uint8_t>(this->cold_white_channel_)] = light::to_uint8_scale(cold);
  levels[static_cast<uint8_t>(this->warm_white_channel_)] = light::to_uint8_scale(warm);
  for (int32_t i = this->first_white_(); i < this->strip_->size(); i += 2) {
    // Brightness and gamma are in the levels already, so past the colour correction of the strip.
    auto view = (*this->strip_)[i];
#if ESPHOME_VERSION_CODE >= VERSION_CODE(2026, 11, 0)
    view.set_raw(Color(levels[0], levels[1], levels[2]));
#else
    view.raw_set_color_correction(&this->raw_);
    view.set_rgb(levels[0], levels[1], levels[2]);
#endif
  }
}

void RgbCctStripLightOutput::write_state(light::LightState *state) {
  this->strip_->schedule_show();

#ifdef USE_POWER_SUPPLY
  // Like AddressableLight::mark_shown_(), but the white ICs count as well.
  bool lit = this->cold_ > 0.0f || this->warm_ > 0.0f;
  for (int32_t i = 0; !lit && i < this->size(); i++) {
    const auto view = (*this)[i];
    lit = view.get_red_raw() > 0 || view.get_green_raw() > 0 || view.get_blue_raw() > 0;
  }
  if (lit) {
    this->power_.request();
  } else {
    this->power_.unrequest();
  }
#endif
}

void RgbCctStripLightOutput::dump_config() {
  if (this->white_ics_) {
    ESP_LOGCONFIG(TAG,
                  "RGB + CCT strip:\n"
                  "  ICs: %" PRId32 " (%" PRId32 " RGB, white on the %s ones)",
                  this->strip_->size(), this->size(), this->white_first_ ? "even" : "odd");
  } else {
    ESP_LOGCONFIG(TAG,
                  "RGB + CCT strip:\n"
                  "  RGB ICs: %" PRId32 ", white on two outputs",
                  this->size());
  }
}

}  // namespace esphome::rgb_cct_strip
