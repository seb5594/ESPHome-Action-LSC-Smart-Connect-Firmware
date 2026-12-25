// Stand-in for ESPHome's helpers.h in tests built with plain g++: an allocator that runs dry on demand.
#pragma once

#include <cstddef>
#include <cstdlib>

namespace esphome {

// How many more allocations succeed, and how many blocks are in use.
extern int allocations_left;
extern int allocations_in_use;

template<typename T> class RAMAllocator {
 public:
  T *allocate(size_t count) {
    if (allocations_left == 0)
      return nullptr;
    allocations_left--;
    allocations_in_use++;
    return static_cast<T *>(std::malloc(count * sizeof(T)));
  }
  void deallocate(T *data, size_t) {
    allocations_in_use--;
    std::free(data);
  }
};

}  // namespace esphome
