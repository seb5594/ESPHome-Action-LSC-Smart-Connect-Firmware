// Stand-in for ESPHome's log.h in tests built with plain g++: the arguments are checked, nothing is printed.
#pragma once

#include <cstdio>

#define TEST_LOG_(tag, ...) \
  do { \
    if (false) { \
      (void) (tag); \
      std::printf(__VA_ARGS__); \
    } \
  } while (false)

#define ESP_LOGE TEST_LOG_
#define ESP_LOGW TEST_LOG_
#define ESP_LOGI TEST_LOG_
#define ESP_LOGD TEST_LOG_
#define ESP_LOGV TEST_LOG_
#define ESP_LOGVV TEST_LOG_
