/*---------------------------------------------------------------------------*/
/* Firmware do No Coletor / Sink (UWSN Piscicultura)                         */
/* Plataforma Alvo: Zolertia Z1 (MSP430F2617 + CC2420)                       */
/* Transceptor Acustico Subaquatico: LinkQuest SoundLink UWM1000 (Datasheet) */
/* Disciplina: Topicos Avancados de Redes (IF747 / CIn-UFPE)                 */
/*---------------------------------------------------------------------------*/

#include "contiki.h"
#include "net/netstack.h"
#include "net/mac/mac-stats.h"
#include "net/rime/rime.h"
#include "net/rime/collect.h"
#include "sys/energest.h"
#include "sys/rtimer.h"
#include "lib/random.h"
#include "dev/leds.h"

#include <stdio.h>
#include <string.h>
#include "water_packet.h"

#ifndef SIM_SEED
#define SIM_SEED 123456UL
#endif

#ifndef SIM_DURATION_SEC
#define SIM_DURATION_SEC 150
#endif

/* Parametros eletricos do MCU Zolertia Z1 (MSP430F2617 @ 3.6 V) */
#define Z1_MCU_CPU_MW        1.8
#define Z1_MCU_LPM_MW        0.00216

#ifdef MODEM_MODE_AIR
#define MODEM_NAME           "Zolertia_Z1_CC2420_RF"
#define MODEM_PWR_TX_MW      62.64
#define MODEM_PWR_RX_MW      67.68
#define MODEM_PWR_SLEEP_MW   0.000072
#else
/* LinkQuest SoundLink UWM1000 Datasheet (12-24 VDC, feixe omnidirecional) */
#define MODEM_NAME           "LinkQuest_UWM1000"
#define MODEM_PWR_TX_MW      2000.0
#define MODEM_PWR_RX_MW      750.0
#define MODEM_PWR_SLEEP_MW   8.0
#endif

static struct collect_conn tc;
static uint32_t total_packets_received = 0;

/* Contadores Energest do Sink apos estabilizacao (25 s) */
static uint32_t last_cpu = 0;
static uint32_t last_lpm = 0;
static uint32_t last_tx  = 0;
static uint32_t last_rx  = 0;

static double acc_cpu_s   = 0.0;
static double acc_lpm_s   = 0.0;
static double acc_tx_s    = 0.0;
static double acc_rx_s    = 0.0;
static double acc_sleep_s = 0.0;
static double total_energy_uJ = 0.0;

static uint32_t update_sink_energy_uJ(void)
{
  energest_flush();

  uint32_t all_cpu = energest_type_time(ENERGEST_TYPE_CPU);
  uint32_t all_lpm = energest_type_time(ENERGEST_TYPE_LPM);
  uint32_t all_tx  = energest_type_time(ENERGEST_TYPE_TRANSMIT);
  uint32_t all_rx  = energest_type_time(ENERGEST_TYPE_LISTEN);

  uint32_t diff_cpu = all_cpu - last_cpu;
  uint32_t diff_lpm = all_lpm - last_lpm;
  uint32_t diff_tx  = all_tx  - last_tx;
  uint32_t diff_rx  = all_rx  - last_rx;

  last_cpu = all_cpu;
  last_lpm = all_lpm;
  last_tx  = all_tx;
  last_rx  = all_rx;

  double t_cpu = (double)diff_cpu / RTIMER_ARCH_SECOND;
  double t_lpm = (double)diff_lpm / RTIMER_ARCH_SECOND;
  double t_tx  = (double)diff_tx  / RTIMER_ARCH_SECOND;
  double t_rx  = (double)diff_rx  / RTIMER_ARCH_SECOND;

  double t_total = t_cpu + t_lpm;
  double t_sleep = t_total - (t_tx + t_rx);
  if(t_sleep < 0.0) {
    t_sleep = 0.0;
  }

  acc_cpu_s   += t_cpu;
  acc_lpm_s   += t_lpm;
  acc_tx_s    += t_tx;
  acc_rx_s    += t_rx;
  acc_sleep_s += t_sleep;

  double cycle_uJ = 1000.0 * (MODEM_PWR_TX_MW    * t_tx    +
                              MODEM_PWR_RX_MW    * t_rx    +
                              MODEM_PWR_SLEEP_MW * t_sleep +
                              Z1_MCU_CPU_MW      * t_cpu   +
                              Z1_MCU_LPM_MW      * t_lpm);
  total_energy_uJ += cycle_uJ;

  return (uint32_t)total_energy_uJ;
}

static void print_sink_stats(const char *tag, uint32_t sink_e_uJ)
{
  printf("[%s] node=1 time=%lu energy_uJ=%lu tx_ms=%lu rx_ms=%lu sleep_ms=%lu cpu_ms=%lu lpm_ms=%lu mac_req=%lu mac_att=%lu mac_ok=%lu mac_noack=%lu mac_col=%lu mac_rex=%lu mac_drop=%lu phy_calls=%lu phy_ok=%lu phy_err=%lu rdc_sent=%lu rdc_blk=%lu cca_busy=%lu air_noack=%lu phy_rx=%lu mac_rx=%lu\n",
         tag,
         (unsigned long)clock_time(),
         (unsigned long)sink_e_uJ,
         (unsigned long)(acc_tx_s * 1000.0 + 0.5),
         (unsigned long)(acc_rx_s * 1000.0 + 0.5),
         (unsigned long)(acc_sleep_s * 1000.0 + 0.5),
         (unsigned long)(acc_cpu_s * 1000.0 + 0.5),
         (unsigned long)(acc_lpm_s * 1000.0 + 0.5),
         (unsigned long)g_mac_stats.tx_requests,
         (unsigned long)g_mac_stats.tx_attempts,
         (unsigned long)g_mac_stats.tx_ok,
         (unsigned long)g_mac_stats.tx_noack,
         (unsigned long)g_mac_stats.tx_collision,
         (unsigned long)g_mac_stats.tx_rexmit,
         (unsigned long)g_mac_stats.tx_drops,
         (unsigned long)g_mac_stats.phy_tx_calls,
         (unsigned long)g_mac_stats.phy_tx_ok,
         (unsigned long)g_mac_stats.phy_tx_err,
         (unsigned long)g_mac_stats.rdc_tx_sent,
         (unsigned long)g_mac_stats.rdc_rx_block,
         (unsigned long)g_mac_stats.cca_busy,
         (unsigned long)g_mac_stats.air_noack,
         (unsigned long)g_mac_stats.phy_rx_frames,
         (unsigned long)g_mac_stats.mac_rx_frames);
}

/* Callback acionado quando o Sink recebe um pacote de dados */
static void recv(const linkaddr_t *originator, uint8_t seqno, uint8_t hops)
{
  (void)originator;
  (void)seqno;
  if(packetbuf_datalen() < sizeof(water_packet_t)) {
    return;
  }

  water_packet_t pkt;
  memcpy(&pkt, packetbuf_dataptr(), sizeof(water_packet_t));

  clock_time_t now = clock_time();
  clock_time_t diff = (now >= pkt.send_timestamp) ? (now - pkt.send_timestamp) : 0;
  uint32_t latency_ms = (uint32_t)((diff * 1000UL) / CLOCK_SECOND);

  total_packets_received++;

  leds_toggle(LEDS_GREEN);

  printf("[SINK RECV] total=%lu node=%u seq=%lu hops=%u latency_ms=%lu temp=%d.%02d ph=%d.%02d turb=%u clor=%u cdom=%u energy_node_uJ=%lu\n",
         (unsigned long)total_packets_received,
         pkt.node_id,
         (unsigned long)pkt.seq_id,
         hops,
         (unsigned long)latency_ms,
         pkt.temp_cdeg / 100, pkt.temp_cdeg % 100,
         pkt.ph_cunit / 100, pkt.ph_cunit % 100,
         pkt.turbidez_ntu,
         pkt.clorofila_ugl,
         pkt.cdom_ppb,
         (unsigned long)pkt.energy_uJ);
}

static const struct collect_callbacks callbacks = { recv };

/*---------------------------------------------------------------------------*/
PROCESS(water_sink_process, "Processo do No Coletor (Sink)");
AUTOSTART_PROCESSES(&water_sink_process);
/*---------------------------------------------------------------------------*/

PROCESS_THREAD(water_sink_process, ev, data)
{
  static struct etimer tick_timer;
  static uint8_t sec_counter = 0;
  static uint8_t final_logged = 0;

  PROCESS_BEGIN();

  random_init((unsigned short)(((SIM_SEED * 31UL) ^ 1337UL) & 0xFFFFUL));

  {
    radio_value_t tx_mode = 0;
    int hw_cca = -1;
    if(NETSTACK_RADIO.get_value(RADIO_PARAM_TX_MODE, &tx_mode) == RADIO_RESULT_OK) {
      hw_cca = (tx_mode & RADIO_TX_MODE_SEND_ON_CCA) ? 1 : 0;
    }
    printf("[SINK INIT] Inicializando No Coletor (Sink) na borda do tanque (modem=%s, mac=%s, rdc=%s, hw_cca=%d, seed=%lu, dur=%d)...\n",
           MODEM_NAME, NETSTACK_MAC.name, NETSTACK_RDC.name, hw_cca,
           (unsigned long)SIM_SEED, SIM_DURATION_SEC);
  }

  collect_open(&tc, 130, COLLECT_ROUTER, &callbacks);
  collect_set_sink(&tc, 1);

  leds_on(LEDS_RED);

  printf("[SINK READY] Sink pronto para receber pacotes dos nos sensores.\n");

  /* Alinha a janela de medicao energetica e contadores MAC com sensores (apos 25 s) */
  etimer_set(&tick_timer, CLOCK_SECOND * 25);
  PROCESS_WAIT_UNTIL(etimer_expired(&tick_timer));

  energest_flush();
  last_cpu = energest_type_time(ENERGEST_TYPE_CPU);
  last_lpm = energest_type_time(ENERGEST_TYPE_LPM);
  last_tx  = energest_type_time(ENERGEST_TYPE_TRANSMIT);
  last_rx  = energest_type_time(ENERGEST_TYPE_LISTEN);
  mac_stats_reset();

  while(1) {
    etimer_set(&tick_timer, CLOCK_SECOND);
    PROCESS_WAIT_UNTIL(etimer_expired(&tick_timer));
    sec_counter++;

    if(!final_logged && clock_seconds() >= (unsigned long)(SIM_DURATION_SEC - 3)) {
      uint32_t sink_e_uJ = update_sink_energy_uJ();
      print_sink_stats("SINK FINAL", sink_e_uJ);
      final_logged = 1;
    } else if(sec_counter >= 5) {
      sec_counter = 0;
      uint32_t sink_e_uJ = update_sink_energy_uJ();
      print_sink_stats("SINK ENERGY", sink_e_uJ);
    }
  }

  PROCESS_END();
}
/*---------------------------------------------------------------------------*/
