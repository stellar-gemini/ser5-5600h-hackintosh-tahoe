// SER5 5600H: temporary experiment for the observed GPP4 GPIO power sequence.
// Only used with the two DSDT-scoped method renames in the accompanying config.
// Darwin keeps the GPIO at the firmware's existing final power-on value.
// Other operating systems retain the original firmware methods unchanged.
DefinitionBlock ("", "SSDT", 2, "SER5", "WFPWR", 0x00000001)
{
    External (\_SB.PCI0.GPP4, DeviceObj)
    External (\_SB.PCI0.GPP4.WFIR, FieldUnitObj)
    External (\_SB.PCI0.GPP4.XPW0, MethodObj)
    External (\_SB.PCI0.GPP4.XPW3, MethodObj)

    Scope (\_SB.PCI0.GPP4)
    {
        Method (_PS0, 0, Serialized)
        {
            If (_OSI ("Darwin"))
            {
                WFIR = 0x00C50000
                Sleep (100)
            }
            Else
            {
                XPW0 ()
            }
        }

        Method (_PS3, 0, Serialized)
        {
            If (LNot (_OSI ("Darwin")))
            {
                XPW3 ()
            }
        }
    }
}
