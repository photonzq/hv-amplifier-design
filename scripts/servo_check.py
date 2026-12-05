"""Where the LT1028 can sit.  (a) As a unity-gain input buffer in series with the signal:
the step response shows its 15 V/us slew limit multiplied by the gain of 40.  (b) As a DC
servo outside the fast path: the output offset with a 3 mV input offset of the discrete
amplifier (and 40 uV of op-amp offset), with and without the servo, and the AC response."""
import hvamp_sim as H
import models
from ngspice_shared import NgSpice

V2 = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k")
models.prepare()
ng = NgSpice()
H.check_step(ng, "vfa", "mje15034", over=dict(V2, inbuf="lt1028"), tag="_v2_lt1028buf", rs=47, cls=(300e-12,))
H.check_step(ng, "vfa", "mje15034", over=dict(V2, inbuf="fast"), tag="_v2_fastbuf", rs=47, cls=(300e-12,))
H.check_op(ng, "vfa", "mje15034", over=dict(V2, vos=3e-3), tag="_v2_vos3m")
H.check_op(ng, "vfa", "mje15034", over=dict(V2, vos=3e-3, servo=1, vos_op=40e-6), tag="_v2_vos3m_servo")
H.check_ac(ng, "vfa", "mje15034", over=dict(V2, vos=3e-3, servo=1, vos_op=40e-6), tag="_v2_servo", rs=47,
           cls=(0, 300e-12))
