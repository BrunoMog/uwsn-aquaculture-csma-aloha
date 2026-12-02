/*
 * Symmetric L2 MAC + harmonized physical RDC/radio counters (IF747 - CSMA vs. ALOHA).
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
  /* Camada RDC / Radio (semantica uniforme nos 4 drivers RDC) */
  uint32_t phy_tx_calls;   /* Invocations of NETSTACK_RADIO.transmit() */
  uint32_t phy_tx_ok;      /* transmit() calls effectively radiated (RADIO_TX_OK; or RADIO_TX_NOACK if RDC_CONF_HARDWARE_ACK=1, unused on Z1) */
  uint32_t phy_tx_err;     /* transmit() calls returning COLLISION/ERR */
  uint32_t rdc_tx_sent;    /* RDC packet sends with >= 1 frame effectively radiated on air */
  uint32_t rdc_rx_block;   /* Aborted locally before TX (RX/pending/burst/rate) */
  uint32_t cca_busy;       /* Aborted by CCA channel busy */
  uint32_t air_noack;      /* Radiated unicast sends (sent_on_air) with no ACK */
  uint32_t phy_rx_frames;  /* Non-ACK frames read from radio into RDC input() */
  uint32_t mac_rx_frames;  /* Frames accepted by RDC and passed to MAC input() */
} mac_stats_t;

extern mac_stats_t g_mac_stats;

void mac_stats_reset(void);

#endif /* MAC_STATS_H_ */
