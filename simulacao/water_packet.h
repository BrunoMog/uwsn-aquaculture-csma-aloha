#ifndef WATER_PACKET_H_
#define WATER_PACKET_H_

#include <stdint.h>

/*
 * Estrutura de dados compactada transmitida pelos nós sensores
 * no tanque de piscicultura (24 bytes).
 */
typedef struct {
  uint16_t node_id;          /* ID do nó sensor originador (ex: 2..6) */
  uint32_t seq_id;           /* Número sequencial do pacote gerado */
  uint32_t send_timestamp;   /* Timestamp de amostragem/envio (clock_time) */
  
  /* Variáveis de Qualidade da Água (em inteiros para compactação) */
  int16_t  temp_cdeg;        /* Temperatura em centésimos de °C (ex: 2750 = 27.50 °C) */
  int16_t  ph_cunit;         /* pH em centésimos (ex: 735 = pH 7.35) */
  uint16_t turbidez_ntu;     /* Turbidez em NTU (faixa 20 a 50) */
  uint16_t clorofila_ugl;    /* Clorofila-a em ug/L (faixa 10 a 40) */
  uint16_t cdom_ppb;         /* Matéria orgânica dissolvida em ppb (faixa 10 a 30) */

  /* Métrica energética acumulada do nó em microjoules (1 mJ = 1000 uJ) */
  uint32_t energy_uJ;        /* Energia consumida acumulada pelo nó (uJ) */
} __attribute__((packed)) water_packet_t;

#endif /* WATER_PACKET_H_ */
