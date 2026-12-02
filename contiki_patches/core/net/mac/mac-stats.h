/*
 * Symmetric L2 MAC statistics counters for CSMA vs. ALOHA evaluation (IF747).
 */
#ifndef MAC_STATS_H_
#define MAC_STATS_H_

#include <stdint.h>

typedef struct {
  uint32_t tx_requests;   /* Upper-layer packets submitted to MAC send() */
  uint32_t tx_attempts;   /* L2 transmission attempts reported by RDC */
  uint32_t tx_ok;         /* Packets finalized with MAC_TX_OK */
  uint32_t tx_noack;      /* Attempts ending in MAC_TX_NOACK */
  uint32_t tx_collision;  /* Attempts ending in MAC_TX_COLLISION */
  uint32_t tx_rexmit;     /* Retransmissions scheduled after failure */
  uint32_t tx_drops;      /* Packets dropped (max retries or queue full) */
} mac_stats_t;

extern mac_stats_t g_mac_stats;

void mac_stats_reset(void);

#endif /* MAC_STATS_H_ */
