CHIPSET_PROFILES = {
    "aurix": {
        "label": "Infineon AURIX TC3xx",
        "core": "TriCore TC1.8",
        "includes": [
            "#include <Std_Types.h>",
            "#include <Rte_{swc_name}.h>",
            "#include <Adc.h>",
            "#include <Can.h>",
            "#include <Dio.h>",
            "/* iLLD low-level drivers */",
            "#include <IfxEvadc_Adc.h>",
            "#include <IfxCan_Can.h>",
            "#include <IfxPort.h>",
        ],
        "adc_comment": "/* EVADC kernel 0 — 12-bit, result in ADCxRESy register */",
        "adc_scale": "/* voltage_mV = (raw * VREF_mV * divider) / 4095 */",
        "can_comment": "/* MULTICAN+ node 0 — CAN FD capable */",
        "safety_note": "/* Safety: SMU monitors ADC/CAN errors; ASIL-D rated */",
    },
    "s32k": {
        "label": "NXP S32K3xx",
        "core": "Arm Cortex-M7",
        "includes": [
            "#include <Std_Types.h>",
            "#include <Rte_{swc_name}.h>",
            "#include <Adc.h>",
            "#include <Can.h>",
            "#include <Dio.h>",
            "/* RTD (NXP Real Time Drivers) */",
            "#include <S32K344.h>",
            "#include <Adc_Ipw.h>",
        ],
        "adc_comment": "/* SAR ADC instance 0 — 12-bit, CTU-triggered */",
        "adc_scale": "/* voltage_mV = (raw * VREF_mV) / 4095 */",
        "can_comment": "/* FlexCAN0 — CAN FD, 96 message buffers */",
        "safety_note": "/* Safety: FCCU collects faults; core lockstep on S32K324/344 */",
    },
    "rh850": {
        "label": "Renesas RH850/E2x",
        "core": "G4MH",
        "includes": [
            "#include <Std_Types.h>",
            "#include <Rte_{swc_name}.h>",
            "#include <Adc.h>",
            "#include <Can.h>",
            "#include <Dio.h>",
            "/* Renesas MCAL headers */",
            "#include <rh850_reg.h>",
        ],
        "adc_comment": "/* ADCA0 unit — 12-bit, scan group SG1 */",
        "adc_scale": "/* voltage_mV = (raw * VREF_mV) / 4095 */",
        "can_comment": "/* RCANFD channel 0 — CAN FD */",
        "safety_note": "/* Safety: ECM error control module; G4MH lockstep on E2L/E2H */",
    },
    "spc58": {
        "label": "STMicroelectronics SPC58 (Chorus)",
        "core": "Power Architecture e200z4/z7",
        "includes": [
            "#include <Std_Types.h>",
            "#include <Rte_{swc_name}.h>",
            "#include <Adc.h>",
            "#include <Can.h>",
            "#include <Dio.h>",
            "/* SPC5Studio generated MCAL */",
            "#include <spc58xx.h>",
        ],
        "adc_comment": "/* SAR ADC0 — 12-bit, CTU-triggered for synchronous sampling */",
        "adc_scale": "/* voltage_mV = (raw * VREF_mV) / 4095 */",
        "can_comment": "/* M_CAN instance 0 (Bosch IP) — CAN FD */",
        "safety_note": "/* Safety: FCCU fault collection; STCU2 LBIST/MBIST at startup */",
    },
    "tms570": {
        "label": "TI TMS570 Hercules",
        "core": "Arm Cortex-R4F (lockstep)",
        "includes": [
            "#include <Std_Types.h>",
            "#include <Rte_{swc_name}.h>",
            "#include <Adc.h>",
            "#include <Can.h>",
            "#include <Dio.h>",
            "/* HALCoGen / AUTOSAR MCAL headers */",
            "#include <sys_common.h>",
            "#include <esm.h>",
        ],
        "adc_comment": "/* MibADC1 — 12-bit, Group1, 24 channels */",
        "adc_scale": "/* voltage_mV = (raw * 3300UL) / 4095 */",
        "can_comment": "/* DCAN1 — CAN 2.0B (no CAN FD on TMS570) */",
        "safety_note": "/* Safety: CCM-R4 lockstep comparator; ESM error signaling; SafeTI */",
    },
}

DEFAULT_CHIPSET = "generic"


def detect_chipset(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ("aurix", "tc3", "tc2", "tricore", "infineon")):
        return "aurix"
    if any(k in t for k in ("s32k", "nxp", "flexcan", "cortex-m7")):
        return "s32k"
    if any(k in t for k in ("rh850", "renesas", "g4mh", "rcanfd")):
        return "rh850"
    if any(k in t for k in ("spc58", "spc57", "chorus", "stm", "mcan", "e200")):
        return "spc58"
    if any(k in t for k in ("tms570", "hercules", "dcan", "mibadc", "ti ")):
        return "tms570"
    return DEFAULT_CHIPSET


def generate_swc(spec: str, chipset: str = None) -> str:
    if chipset is None:
        chipset = detect_chipset(spec)

    profile = CHIPSET_PROFILES.get(chipset)

    swc_name = "BatteryMonitor"
    if "can" in spec.lower():
        swc_name = "CanHandler"
    elif "diag" in spec.lower():
        swc_name = "DiagnosticManager"
    elif "motor" in spec.lower() or "pwm" in spec.lower():
        swc_name = "MotorController"

    if profile is None:
        return _generic_swc(spec, swc_name)

    includes = "\n".join(
        inc.replace("{swc_name}", swc_name) for inc in profile["includes"]
    )
    label = profile["label"]
    core = profile["core"]
    adc_comment = profile["adc_comment"]
    adc_scale = profile["adc_scale"]
    can_comment = profile["can_comment"]
    safety_note = profile["safety_note"]

    return f"""/* ============================================================
 * AUTOSAR SWC: {swc_name}
 * Target chipset : {label} ({core})
 * Spec           : {spec}
 * ============================================================ */

{includes}

/* ---- Port interface declarations (generated by RTE tool) ---- */
/* Rte_Read_RpBatteryVoltage_Value(&voltage)                     */
/* Rte_Write_PpBatteryStatus_Voltage(voltage)                    */
/* Rte_Call_DiagEvent_SetEventStatus(status)                     */

#define BATTERY_UNDERVOLTAGE_MV   11000U
#define BATTERY_OVERVOLTAGE_MV    15000U
#define BATTERY_OVERTEMP_DEG       60U
#define ADC_REF_MV                 5000U
#define ADC_MAX_COUNTS             4095U

{adc_comment}
{adc_scale}
{can_comment}
{safety_note}

FUNC(void, SWC_CODE) {swc_name}_10ms_Runnable(void)
{{
    Adc_ValueGroupType adcResults[2];
    uint16 voltage_mV;
    uint16 temperature_degC;
    Std_ReturnType ret;

    /* --- ADC Read: battery voltage and temperature --- */
    ret = Adc_ReadGroup(AdcConf_AdcGroup_{swc_name}, adcResults);
    if (ret != E_OK) {{
        Rte_Call_DiagEvent_SetEventStatus(DEM_EVENT_STATUS_FAILED);
        return;
    }}

    voltage_mV    = (uint16)((adcResults[0] * ADC_REF_MV) / ADC_MAX_COUNTS);
    temperature_degC = (uint16)((adcResults[1] * 150UL)   / ADC_MAX_COUNTS);

    /* --- Write outputs via RTE --- */
    Rte_Write_PpBatteryVoltage_mV(voltage_mV);
    Rte_Write_PpBatteryTemp_degC(temperature_degC);

    /* --- Fault detection --- */
    if (voltage_mV < BATTERY_UNDERVOLTAGE_MV) {{
        Rte_Call_DiagEvent_SetEventStatus(DEM_EVENT_STATUS_FAILED);
    }} else if (voltage_mV > BATTERY_OVERVOLTAGE_MV) {{
        Rte_Call_DiagEvent_SetEventStatus(DEM_EVENT_STATUS_FAILED);
    }} else {{
        Rte_Call_DiagEvent_SetEventStatus(DEM_EVENT_STATUS_PASSED);
    }}

    if (temperature_degC > BATTERY_OVERTEMP_DEG) {{
        Rte_Call_TempFaultEvent_SetEventStatus(DEM_EVENT_STATUS_FAILED);
    }} else {{
        Rte_Call_TempFaultEvent_SetEventStatus(DEM_EVENT_STATUS_PASSED);
    }}
}}

FUNC(void, SWC_CODE) {swc_name}_Init_Runnable(void)
{{
    /* Called once at ECU startup via RTE InitEvent */
    Adc_SetupResultBuffer(AdcConf_AdcGroup_{swc_name}, &adcResults[0]);
    Adc_StartGroupConversion(AdcConf_AdcGroup_{swc_name});
}}
"""


def _generic_swc(spec: str, swc_name: str) -> str:
    return f"""/* ============================================================
 * AUTOSAR SWC: {swc_name}
 * Target chipset : Generic (no chipset specified)
 * Spec           : {spec}
 * ============================================================ */

#include <Std_Types.h>
#include <Rte_{swc_name}.h>
#include <Adc.h>
#include <Can.h>

FUNC(void, SWC_CODE) {swc_name}_10ms_Runnable(void)
{{
    /* TODO: implement spec — {spec} */
    Adc_ValueGroupType result[1];
    Adc_ReadGroup(AdcConf_AdcGroup_Main, result);
    Rte_Write_PpOutput_Value((uint16)result[0]);
}}
"""
