APPS += powertrace

CONTIKI_PROJECT = projeto_sensor projeto_sink

ifdef SEND_INTERVAL_SEC
CFLAGS += -DSEND_INTERVAL_SEC=$(SEND_INTERVAL_SEC)
endif

ifdef SIM_SEED
CFLAGS += -DSIM_SEED=$(SIM_SEED)UL
endif

ifdef SIM_DURATION_SEC
CFLAGS += -DSIM_DURATION_SEC=$(SIM_DURATION_SEC)
endif

# Perfil energetico do transceptor:
#   MODEM_MODE=UWM1000 (padrao) -> Modem Acustico Subaquatico LinkQuest SoundLink UWM1000
#   MODEM_MODE=AIR              -> Radio RF 2.4 GHz nativo do Zolertia Z1 (CC2420)
MODEM_MODE ?= UWM1000
CFLAGS += -DMODEM_MODE_$(MODEM_MODE)=1

# Arquitetura MAC/RDC:
#   MAC_MODE=CSMA      (padrao) -> CSMA + ContikiMAC 8 Hz (CCA + duty cycling)
#   MAC_MODE=CSMA_ON            -> CSMA + NullRDC AutoACK (CCA + radio sempre ligado)
#   MAC_MODE=ALOHA_RDC          -> Pure ALOHA + AlohaRDC (sem CCA + duty cycle ALOHA_DC)
#   MAC_MODE=ALOHA_ON           -> Pure ALOHA + AlohaAlwaysOn (sem CCA + radio sempre ligado)
MAC_MODE ?= CSMA
ALOHA_DC ?= 455

ifeq ($(MAC_MODE),CSMA)
  CFLAGS += -DNETSTACK_CONF_MAC=csma_driver -DNETSTACK_CONF_RDC=contikimac_driver
else ifeq ($(MAC_MODE),CSMA_ON)
  CFLAGS += -DNETSTACK_CONF_MAC=csma_driver -DNETSTACK_CONF_RDC=nullrdc_driver -DNULLRDC_CONF_802154_AUTOACK=1
else ifeq ($(MAC_MODE),ALOHA_RDC)
  CFLAGS += -DNETSTACK_CONF_MAC=aloha_driver -DNETSTACK_CONF_RDC=contikimac_aloha_driver_rdc -DALOHA_RDC_CCA_ACTIVE_TIME=$(ALOHA_DC)
else ifeq ($(MAC_MODE),ALOHA_ON)
  CFLAGS += -DNETSTACK_CONF_MAC=aloha_driver -DNETSTACK_CONF_RDC=contikimac_aloha_driver_radio_always_on
else
  $(error MAC_MODE invalido: $(MAC_MODE). Use CSMA, CSMA_ON, ALOHA_RDC ou ALOHA_ON)
endif

# Diretorio de objetos isolado por arquitetura MAC/RDC
# 'override' impede que contiki/Makefile.include sobrescreva OBJECTDIR para obj_z1
override OBJECTDIR = obj_z1_$(MAC_MODE)

CONTIKI = ../contiki
CONTIKI_WITH_RIME = 1

include $(CONTIKI)/Makefile.include
