#include "net/mac/mac-stats.h"
#include <string.h>

mac_stats_t g_mac_stats;

void
mac_stats_reset(void)
{
  memset(&g_mac_stats, 0, sizeof(g_mac_stats));
}
