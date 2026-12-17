OPENQASM 2.0;
include "qelib1.inc";
qreg q[2];
creg c[2];
// Same ideal endpoint unitary up to global sign. No barrier dynamics.
x q[0];
s q[1];
cy q[1],q[0];
measure q -> c;
