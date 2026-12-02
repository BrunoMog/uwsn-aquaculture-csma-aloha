/*---------------------------------------------------------------------------*/
/* Firmware do No Sensor de Qualidade da Agua (UWSN Piscicultura)            */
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

#ifndef SEND_INTERVAL_SEC
#define SEND_INTERVAL_SEC 4
#endif

/*
 * Parametros eletricos do microcontrolador Zolertia Z1 (MSP430F2617 @ 3.6 V)
 * - CPU ativo @ 8 MHz: 0.50 mA * 3.6 V = 1.80 mW
 * - LPM3 (Low Power Mode): 0.6 uA * 3.6 V = 0.00216 mW
 */
#define Z1_MCU_CPU_MW        1.8
#define Z1_MCU_LPM_MW        0.00216

#ifdef MODEM_MODE_AIR
/*
 * Cenario Comparativo Acima da Agua (Superficie, RF 2.4 GHz):
 * Transceptor CC2420 nativo do Zolertia Z1 @ 3.6 V
 * - TX @ 0 dBm: 17.4 mA * 3.6 V = 62.64 mW
 * - RX / Listen: 18.8 mA * 3.6 V = 67.68 mW
 * - Power Down / Sleep: 0.02 uA * 3.6 V = 0.000072 mW
 */
#define MODEM_NAME           "Zolertia_Z1_CC2420_RF"
#define MODEM_PWR_TX_MW      62.64
#define MODEM_PWR_RX_MW      67.68
#define MODEM_PWR_SLEEP_MW   0.000072
#else
/*
 * Cenario Subaquatico Principal:
 * Modem Acustico LinkQuest SoundLink UWM1000 (Shallow Water, Super Low Power)
 * Datasheet oficial (12-24 VDC, feixe omnidirecional 210 graus, 26.77-44.62 kHz):
 * - Transmit Mode (Omni): 2.0 W  = 2000.0 mW
 * - Receive Mode:         0.75 W =  750.0 mW
 * - Sleep Mode:           8 mW   =    8.0 mW
 */
#define MODEM_NAME           "LinkQuest_UWM1000"
#define MODEM_PWR_TX_MW      2000.0
#define MODEM_PWR_RX_MW      750.0
#define MODEM_PWR_SLEEP_MW   8.0
#endif

static struct collect_conn tc;
static uint32_t seq_counter = 0;

/* Contadores cumulativos do Energest apos a janela de estabilizacao (25 s) */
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

/*
 * Atualiza tempos por estado e acumula energia em microjoules (uJ) sem dupla
 * contagem entre os estados exclusivos do transceptor (TX, RX e Sleep).
 */
static uint32_t update_energy_uJ(void)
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

  /* E (uJ) = 1000 * [ P_mW * t_s ] */
  double cycle_uJ = 1000.0 * (MODEM_PWR_TX_MW    * t_tx    +
                              MODEM_PWR_RX_MW    * t_rx    +
                              MODEM_PWR_SLEEP_MW * t_sleep +
                              Z1_MCU_CPU_MW      * t_cpu   +
                              Z1_MCU_LPM_MW      * t_lpm);
  total_energy_uJ += cycle_uJ;

  return (uint32_t)total_energy_uJ;
}

/* Gera leituras ambientais realistas para tanques de piscicultura */
static void sample_water_sensors(water_packet_t *pkt, uint16_t node_id)
{
  pkt->node_id = node_id;
  pkt->seq_id = seq_counter++;
  pkt->send_timestamp = clock_time();

  pkt->temp_cdeg     = 2600 + (random_rand() % 401); /* 26.00 a 30.00 C */
  pkt->ph_cunit      = 650  + (random_rand() % 201); /* pH 6.50 a 8.50 */
  pkt->turbidez_ntu  = 20   + (random_rand() % 31);  /* 20 a 50 NTU */
  pkt->clorofila_ugl = 10   + (random_rand() % 31);  /* 10 a 40 ug/L */
  pkt->cdom_ppb      = 10   + (random_rand() % 21);  /* 10 a 30 ppb */

  pkt->energy_uJ = update_energy_uJ();
}

static void recv(const linkaddr_t *originator, uint8_t seqno, uint8_t hops)
{
  (void)originator;
  (void)seqno;
  (void)hops;
}

static const struct collect_callbacks callbacks = { recv };

/*---------------------------------------------------------------------------*/
PROCESS(water_sensor_process, "Processo do No Sensor de Piscicultura");
AUTOSTART_PROCESSES(&water_sensor_process);
/*---------------------------------------------------------------------------*/

PROCESS_THREAD(water_sensor_process, ev, data)
{
  static struct etimer periodic_timer;
  static struct etimer jitter_timer;
  static water_packet_t packet;
  static uint16_t my_id;
  static linkaddr_t oldparent;

  PROCESS_BEGIN();

  my_id = linkaddr_node_addr.u8[0];

  /* Semeia o PRNG com o ID do no para desacoplar transmissao entre sensores */
  random_init(my_id * 1337);

  {
    radio_value_t tx_mode = 0;
    int hw_cca = -1;
    if(NETSTACK_RADIO.get_value(RADIO_PARAM_TX_MODE, &tx_mode) == RADIO_RESULT_OK) {
      hw_cca = (tx_mode & RADIO_TX_MODE_SEND_ON_CCA) ? 1 : 0;
    }
    printf("[SENSOR INIT] No Sensor ID=%u iniciado (intervalo=%d s, modem=%s, mac=%s, rdc=%s, hw_cca=%d)\n",
           my_id, SEND_INTERVAL_SEC, MODEM_NAME,
           NETSTACK_MAC.name, NETSTACK_RDC.name, hw_cca);
  }

  collect_open(&tc, 130, COLLECT_ROUTER, &callbacks);

  /* Tempo de estabilizacao da arvore de roteamento Rime Collect (25 s) */
  etimer_set(&periodic_timer, CLOCK_SECOND * 25);
  PROCESS_WAIT_UNTIL(etimer_expired(&periodic_timer));

  /* Zera a referencia do Energest e contadores MAC apos convergencia inicial */
  energest_flush();
  last_cpu = energest_type_time(ENERGEST_TYPE_CPU);
  last_lpm = energest_type_time(ENERGEST_TYPE_LPM);
  last_tx  = energest_type_time(ENERGEST_TYPE_TRANSMIT);
  last_rx  = energest_type_time(ENERGEST_TYPE_LISTEN);
  mac_stats_reset();

  while(1) {
    etimer_set(&periodic_timer, CLOCK_SECOND * SEND_INTERVAL_SEC);

    /* Jitter aleatorio de ate 0.5 s para evitar sincronia de transmissoes */
    clock_time_t jitter = (random_rand() % (CLOCK_SECOND / 2));
    etimer_set(&jitter_timer, jitter);
    PROCESS_WAIT_UNTIL(etimer_expired(&jitter_timer));

    sample_water_sensors(&packet, my_id);

    printf("[SENSOR TX] node=%u seq=%lu time=%lu temp=%d.%02d ph=%d.%02d turb=%u clor=%u cdom=%u energy_uJ=%lu tx_ms=%lu rx_ms=%lu sleep_ms=%lu cpu_ms=%lu lpm_ms=%lu mac_req=%lu mac_att=%lu mac_ok=%lu mac_noack=%lu mac_col=%lu mac_rex=%lu mac_drop=%lu\n",
           packet.node_id,
           (unsigned long)packet.seq_id,
           (unsigned long)packet.send_timestamp,
           packet.temp_cdeg / 100, packet.temp_cdeg % 100,
           packet.ph_cunit / 100, packet.ph_cunit % 100,
           packet.turbidez_ntu,
           packet.clorofila_ugl,
           packet.cdom_ppb,
           (unsigned long)packet.energy_uJ,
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
           (unsigned long)g_mac_stats.tx_drops);

    packetbuf_clear();
    packetbuf_copyfrom(&packet, sizeof(water_packet_t));

    leds_on(LEDS_GREEN);
    collect_send(&tc, 15);
    leds_off(LEDS_GREEN);

    /* Atualiza enlaces da topologia multi-hop no Visualizer do Cooja */
    const linkaddr_t *parent = collect_parent(&tc);
    if(!linkaddr_cmp(parent, &oldparent)) {
      if(!linkaddr_cmp(&oldparent, &linkaddr_null)) {
        printf("#L %d 0\n", oldparent.u8[0]);
      }
      if(!linkaddr_cmp(parent, &linkaddr_null)) {
        printf("#L %d 1\n", parent->u8[0]);
      }
      linkaddr_copy(&oldparent, parent);
    }

    PROCESS_WAIT_UNTIL(etimer_expired(&periodic_timer));
  }

  PROCESS_END();
}
/*---------------------------------------------------------------------------*/
