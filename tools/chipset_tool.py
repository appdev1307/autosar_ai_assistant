CHIPSET_SPECS = {
    "aurix": {
        "name": "Infineon AURIX TC3xx",
        "core": "TriCore TC1.8 (up to 4 cores, 300 MHz)",
        "safety": "ASIL-D, SMU, CPU lockstep (TC37x+)",
        "can": "MULTICAN+: up to 18 CAN FD nodes (TC39x), ISO CAN FD up to 8 Mbps",
        "adc": "EVADC: 12-bit SAR, up to 12 kernels × 8 channels = 96 ch total",
        "spi": "QSPI0–QSPI5: up to 50 MHz, 2–32 bit word",
        "timers": "GTM (TOM/ATOM/TIM/MCS): complex PWM, capture, motor sequencing",
        "flash": "Up to 16 MB PFlash + 4 MB DFlash (TC39x), ECC protected",
        "sram": "Up to 6.9 MB SRAM with ECC (TC39x)",
        "mcal": "iLLD-based MCAL from Infineon; certified wrappers from Vector/ETAS/EB",
        "toolchain": "AURIX Development Studio (ADS), HighTec GCC, Tasking, TRACE32",
        "variants": ["TC33x (1-core)", "TC36x (2-core)", "TC37x (2-core lockstep)", "TC38x (3-core)", "TC39x (4-core)"],
    },
    "s32k": {
        "name": "NXP S32K3xx",
        "core": "Arm Cortex-M7 dual-core, up to 240 MHz",
        "safety": "ASIL-D, FCCU, core lockstep (S32K324/344), HSE security engine",
        "can": "FlexCAN: up to 6 CAN FD nodes, ISO CAN FD up to 8 Mbps, 96 MBs each",
        "adc": "SAR ADC: 3 instances × 32 channels = 96 ch, 12-bit, 1 MSPS",
        "spi": "LPSPI0–LPSPI5: up to 40 MHz, 4–32 bit",
        "timers": "eMIOS: 2 × 24 channels for PWM, input capture, modulus counter",
        "flash": "Up to 4 MB code flash + 256 KB data flash, ECC protected",
        "sram": "Up to 512 KB SRAM with ECC",
        "mcal": "RTD (Real Time Drivers) from NXP — AUTOSAR R4.7 certified",
        "toolchain": "S32 Design Studio (S32DS), S32 Configuration Tools (S32CT), J-Link",
        "variants": ["S32K312 (1-core)", "S32K314 (2-core)", "S32K324 (lockstep)", "S32K344 (full lockstep)"],
    },
    "rh850": {
        "name": "Renesas RH850/E2x",
        "core": "G4MH 32-bit RISC (up to 6 cores, 240 MHz)",
        "safety": "ASIL-D, ECM, G4MH lockstep (E2L/E2H), FCLA glitch filter",
        "can": "RCANFD: up to 14 CAN FD channels (U2A), ISO CAN FD up to 5 Mbps",
        "adc": "ADCA: 12-bit SAR, up to 2 units × 32 channels = 64 ch",
        "spi": "CSIH: up to 8 channels, 50 MHz, 4–32 bit",
        "timers": "TAUD (16ch) + TAUJ (4ch): PWM, input capture, interval",
        "flash": "Up to 16 MB code flash + 2 MB data flash, ECC protected",
        "sram": "Up to 12 MB SRAM with ECC (U2A)",
        "mcal": "Renesas AUTOSAR MCAL for RH850/E2x and U2A/U2B",
        "toolchain": "CS+ (Code Studio), e² studio, TRACE32, GHS MULTI",
        "variants": ["E2M (single)", "E2L (dual lockstep)", "E2H (6-core)", "U2A (4-core G4MH2)", "U2B"],
    },
    "spc58": {
        "name": "STMicroelectronics SPC58 (Chorus)",
        "core": "Power Architecture e200z4/z7 (up to 4 cores, 200 MHz)",
        "safety": "ASIL-D, FCCU, STCU2 LBIST/MBIST, core lockstep (SPC584C)",
        "can": "M_CAN (Bosch IP): up to 8 CAN FD instances, ISO CAN FD up to 8 Mbps",
        "adc": "SAR ADC: 4 instances × 16 channels = 64 ch, 12-bit, CTU-triggered",
        "spi": "DSPI: 6 instances, 40 MHz, 4–16 bit, 8 CS per module",
        "timers": "eMIOS: 32 unified channels per cluster, STM/PIT for OS tick",
        "flash": "Up to 10 MB code flash + 512 KB data flash, ECC protected",
        "sram": "Up to 1.5 MB SRAM with ECC",
        "mcal": "SPC5Studio AUTOSAR MCAL (Eclipse-based, includes BSW configurator)",
        "toolchain": "SPC5Studio, TRACE32, PLS UDE, GCC for Power Architecture",
        "variants": ["SPC584B (1-core)", "SPC584C (2-core)", "SPC58EC (4-core + FlexRay)", "SPC58EG (4-core + FlexRay + Ethernet)"],
    },
    "tms570": {
        "name": "TI TMS570 Hercules",
        "core": "Arm Cortex-R4F dual lockstep (up to 220 MHz) / Cortex-R5F (RM57, 330 MHz)",
        "safety": "ASIL-D (IEC 61508 SIL-3), CCM-R4 lockstep, ESM, SafeTI diagnostic library",
        "can": "DCAN: 3 nodes, CAN 2.0B only (no CAN FD). Use external TCAN4550 for CAN FD.",
        "adc": "MibADC: 2 instances × 24 channels = 48 ch, 12-bit, MibRAM buffered",
        "spi": "MibSPI: 5 instances + 2 SPI, 50 MHz, transfer RAM for background DMA",
        "timers": "N2HET: 2 modules (32+24 pins), programmable timer co-processor for PWM/capture",
        "flash": "Up to 4 MB code flash + 512 KB data flash, ECC protected",
        "sram": "Up to 512 KB SRAM with ECC",
        "mcal": "HALCoGen (free TI tool) for driver generation; AUTOSAR MCAL from Vector/EB",
        "toolchain": "Code Composer Studio (CCS), HALCoGen, XDS110/XDS200 probe, TI ARM CGT",
        "variants": ["TMS570LS12x", "TMS570LC43x (4MB flash)", "RM57L843 (Cortex-R5F, highest perf)"],
    },
}


def get_chipset_info(chipset_key: str) -> dict:
    key = chipset_key.lower()
    if key not in CHIPSET_SPECS:
        available = ", ".join(CHIPSET_SPECS.keys())
        return {"error": f"Unknown chipset '{chipset_key}'. Available: {available}"}
    return CHIPSET_SPECS[key]


def format_chipset_summary(chipset_key: str) -> str:
    info = get_chipset_info(chipset_key)
    if "error" in info:
        return info["error"]

    lines = [
        f"Chipset  : {info['name']}",
        f"Core     : {info['core']}",
        f"Safety   : {info['safety']}",
        f"CAN      : {info['can']}",
        f"ADC      : {info['adc']}",
        f"SPI      : {info['spi']}",
        f"Timers   : {info['timers']}",
        f"Flash    : {info['flash']}",
        f"SRAM     : {info['sram']}",
        f"MCAL     : {info['mcal']}",
        f"Toolchain: {info['toolchain']}",
        f"Variants : {', '.join(info['variants'])}",
    ]
    return "\n".join(lines)


SUPPORTED_CHIPSETS = list(CHIPSET_SPECS.keys())
