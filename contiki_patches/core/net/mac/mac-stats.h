/*
 * Symmetric L2 MAC + physical RDC statistics counters for CSMA vs. ALOHA (IF747).
 */
#ifndef MAC_STATS_H_
#define MAC_STATS_H_

#include <stdint.h>

typedef struct {
  /* Camada MAC (status retornados pelo RDC e fila de vizinhos) */
  uint32_t tx_requests;    /* Upper-layer packets submitted to MAC send() */
  uint32_t tx_attempts;    /* Callbacks reported to MAC packet_sent() */
  uint32_t tx_ok;          /* Packets finalized with MAC_TX_OK */
  uint32_t tx_noack;       /* MAC_TX_NOACK statuses received by MAC */
  uint32_t tx_collision;   /* MAC_TX_COLLISION statuses received by MAC */
  uint32_t tx_rexmit;      /* Retransmissions scheduled by MAC */
  uint32_t tx_drops;       /* Packets dropped (max retries or queue full) */
  /* Camada RDC / Radio (eventos fisicos separados de bloqueios locais) */
  uint32_t phy_tx_frames;  /* Actual NETSTACK_RADIO.transmit() calls on air */
  uint32_t rdc_tx_sent;    /* Packet attempts that actually transmitted on air */
  uint32_t rdc_rx_block;   /* Aborted before TX: local radio receiving/pending/burst */
  uint32_t cca_busy;       /* Aborted before TX: CCA detected channel busy */
  uint32_t air_noack;      /* Sent on air (unicast) and received no ACK */
  uint32_t phy_rx_frames;  /* Data frames received & accepted at RDC */
} mac_stats_t;

extern mac_stats_t g_mac_stats;

void mac_stats_reset(void);

#endif /* MAC_STATS_H_ */
