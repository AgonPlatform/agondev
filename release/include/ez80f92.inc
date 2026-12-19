; eZ80F92 I/O and vector constants. See PS0153.
;
; Programmable Reload Counter/Timers 
.equ TMR0_CTL       , 0x80
.equ TMR0_DR_L      , 0x81
.equ TMR0_RR_L      , 0x81
.equ TMR0_DR_H      , 0x82
.equ TMR0_RR_H      , 0x82
.equ TMR1_CTL       , 0x83
.equ TMR1_DR_L      , 0x84
.equ TMR1_RR_L      , 0x84
.equ TMR1_DR_H      , 0x85
.equ TMR1_RR_H      , 0x85
.equ TMR2_CTL       , 0x86
.equ TMR2_DR_L      , 0x87
.equ TMR2_RR_L      , 0x87
.equ TMR2_DR_H      , 0x88
.equ TMR2_RR_H      , 0x88
.equ TMR3_CTL       , 0x89
.equ TMR3_DR_L      , 0x8A
.equ TMR3_RR_L      , 0x8A
.equ TMR3_DR_H      , 0x8B
.equ TMR3_RR_H      , 0x8B
.equ TMR4_CTL       , 0x8C
.equ TMR4_DR_L      , 0x8D
.equ TMR4_RR_L      , 0x8D
.equ TMR4_DR_H      , 0x8E
.equ TMR4_RR_H      , 0x8E
.equ TMR5_CTL       , 0x8F
.equ TMR5_DR_L      , 0x90
.equ TMR5_RR_L      , 0x90
.equ TMR5_DR_H      , 0x91
.equ TMR5_RR_H      , 0x91
.equ TMR_ISS        , 0x92

; Watch-Dog Timer 
.equ WDT_CTL        , 0x93
.equ WDT_RR         , 0x94

; General-Purpose IO Ports 
.equ PB_DR          , 0x9A
.equ PB_DDR         , 0x9B
.equ PB_ALT1        , 0x9C
.equ PB_ALT2        , 0x9D
.equ PC_DR          , 0x9E
.equ PC_DDR         , 0x9F
.equ PC_ALT1        , 0xA0
.equ PC_ALT2        , 0xA1
.equ PD_DR          , 0xA2
.equ PD_DDR         , 0xA3
.equ PD_ALT1        , 0xA4
.equ PD_ALT2        , 0xA5

; Chip Select/Wait State Generator 
.equ CS0_LBR        , 0xA8
.equ CS0_UBR        , 0xA9
.equ CS0_CTL        , 0xAA
.equ CS1_LBR        , 0xAB
.equ CS1_UBR        , 0xAC
.equ CS1_CTL        , 0xAD
.equ CS2_LBR        , 0xAE
.equ CS2_UBR        , 0xAF
.equ CS2_CTL        , 0xB0
.equ CS3_LBR        , 0xB1
.equ CS3_UBR        , 0xB2
.equ CS3_CTL        , 0xB3

; On-Chip Random Access Memory Control 
.equ RAM_CTL        , 0xB4
.equ RAM_ADDR_U     , 0xB5

; Serial Peripheral Interface 
.equ SPI_BRG_L      , 0xB8
.equ SPI_BRG_H      , 0xB9
.equ SPI_CTL        , 0xBA
.equ SPI_SR         , 0xBB
.equ SPI_TSR        , 0xBC
.equ SPI_RBR        , 0xBC

; Infrared Encoder/Decoder 
.equ IR_CTL         , 0xBF

; Universal Asynchronous Receiver/Transmitter 0 (UART0) 
.equ UART0_RBR      , 0xC0
.equ UART0_THR      , 0xC0
.equ UART0_BRG_L    , 0xC0
.equ UART0_IER      , 0xC1
.equ UART0_BRG_H    , 0xC1
.equ UART0_IIR      , 0xC2
.equ UART0_FCTL     , 0xC2
.equ UART0_LCTL     , 0xC3
.equ UART0_MCTL     , 0xC4
.equ UART0_LSR      , 0xC5
.equ UART0_MSR      , 0xC6
.equ UART0_SPR      , 0xC7

; UART0 LSR bit positions
.equ UART0_LSR_ERR  , 0x80
.equ UART0_LSR_TEMT , 0x40
.equ UART0_LSR_THRE , 0x20
.equ UART0_LSR_BI   , 0x10
.equ UART0_LSR_FE   , 0x08
.equ UART0_LSR_PE   , 0x04
.equ UART0_LSR_OE   , 0x02
.equ UART0_LSR_DR   , 0x01

; Inter-Integrated Circuit Bus Control (I2C) 
.equ I2C_SAR        , 0xC8
.equ I2C_XSAR       , 0xC9
.equ I2C_DR         , 0xCA
.equ I2C_CTL        , 0xCB
.equ I2C_SR         , 0xCC
.equ I2C_CCR        , 0xCC
.equ I2C_SRR        , 0xCD

; Universal Asynchronous Receiver/Transmitter 1 (UART1) 
.equ UART1_RBR      , 0xD0
.equ UART1_THR      , 0xD0
.equ UART1_BRG_L    , 0xD0
.equ UART1_IER      , 0xD1
.equ UART1_BRG_H    , 0xD1
.equ UART1_IIR      , 0xD2
.equ UART1_FCTL     , 0xD2
.equ UART1_LCTL     , 0xD3
.equ UART1_MCTL     , 0xD4
.equ UART1_LSR      , 0xD5
.equ UART1_MSR      , 0xD6
.equ UART1_SPR      , 0xD7

; UART1 LSR bit positions
.equ UART1_LSR_ERR  , 0x80
.equ UART1_LSR_TEMT , 0x40
.equ UART1_LSR_THRE , 0x20
.equ UART1_LSR_BI   , 0x10
.equ UART1_LSR_FE   , 0x08
.equ UART1_LSR_PE   , 0x04
.equ UART1_LSR_OE   , 0x02
.equ UART1_LSR_DR   , 0x01

; Low-Power Control 
.equ CLK_PPD1       , 0xDB
.equ CLK_PPD2       , 0xDC

; Real-Time Clock 
.equ RTC_SEC        , 0xE0
.equ RTC_MIN        , 0xE1
.equ RTC_HRS        , 0xE2
.equ RTC_DOW        , 0xE3
.equ RTC_DOM        , 0xE4
.equ RTC_MON        , 0xE5
.equ RTC_YR         , 0xE6
.equ RTC_CEN        , 0xE7
.equ RTC_ASEC       , 0xE8
.equ RTC_AMIN       , 0xE9
.equ RTC_AHRS       , 0xEA
.equ RTC_ADOW       , 0xEB
.equ RTC_ACTRL      , 0xEC
.equ RTC_CTRL       , 0xED

; Chip Select Bus Mode Control 
.equ CS0_BMC        , 0xF0
.equ CS1_BMC        , 0xF1
.equ CS2_BMC        , 0xF2
.equ CS3_BMC        , 0xF3

; On-Chip Flash Memory Control 
.equ FLASH_KEY      , 0xF5
.equ FLASH_DATA     , 0xF6
.equ FLASH_ADDR_U   , 0xF7
.equ FLASH_CTRL     , 0xF8
.equ FLASH_FDIV     , 0xF9
.equ FLASH_PROT     , 0xFA
.equ FLASH_IRQ      , 0xFB
.equ FLASH_PAGE     , 0xFC
.equ FLASH_ROW      , 0xFD
.equ FLASH_COL      , 0xFE
.equ FLASH_PGCTL    , 0xFF

; Unspecified register definitions
.equ RAM_CTL0       , RAM_CTL

; Interrupt vector of.equs for.equ_vector                              
.equ FLASH_IVECT    , 0x08
.equ PRT0_IVECT     , 0x0A
.equ PRT1_IVECT     , 0x0C
.equ PRT2_IVECT     , 0x0E
.equ PRT3_IVECT     , 0x10
.equ PRT4_IVECT     , 0x12
.equ PRT5_IVECT     , 0x14
.equ RTC_IVECT      , 0x16
.equ UART0_IVECT    , 0x18
.equ UART1_IVECT    , 0x1A
.equ I2C_IVECT      , 0x1C
.equ SPI_IVECT      , 0x1E

.equ PORTB0_IVECT   , 0x30
.equ PORTB1_IVECT   , 0x32
.equ PORTB2_IVECT   , 0x34
.equ PORTB3_IVECT   , 0x36
.equ PORTB4_IVECT   , 0x38
.equ PORTB5_IVECT   , 0x3A
.equ PORTB6_IVECT   , 0x3C
.equ PORTB7_IVECT   , 0x3E

.equ PORTC0_IVECT   , 0x40
.equ PORTC1_IVECT   , 0x42
.equ PORTC2_IVECT   , 0x44
.equ PORTC3_IVECT   , 0x46
.equ PORTC4_IVECT   , 0x48
.equ PORTC5_IVECT   , 0x4A
.equ PORTC6_IVECT   , 0x4C
.equ PORTC7_IVECT   , 0x4E

.equ PORTD0_IVECT   , 0x50
.equ PORTD1_IVECT   , 0x52
.equ PORTD2_IVECT   , 0x54
.equ PORTD3_IVECT   , 0x56
.equ PORTD4_IVECT   , 0x58
.equ PORTD5_IVECT   , 0x5A
.equ PORTD6_IVECT   , 0x5C
.equ PORTD7_IVECT   , 0x5E
