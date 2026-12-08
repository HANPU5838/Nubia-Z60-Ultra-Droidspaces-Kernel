import re, sys
K = sys.argv[1] if len(sys.argv) > 1 else '.'
p = K + '/include/linux/sched.h'
s = open(p).read()
s2 = re.sub(r'#ifdef CONFIG_SYSVIPC\n\tstruct sysv_sem\s+sysvsem;\n\tstruct sysv_shm\s+sysvshm;\n#endif\n', '', s)
assert s2 != s, 'sysvipc block not found'
old = '\tANDROID_KABI_RESERVE(4);\n\tANDROID_KABI_RESERVE(5);\n\tANDROID_KABI_RESERVE(6);\n'
new = ('\tANDROID_KABI_USE(4, struct sysv_sem sysvsem);\n'
       '#ifdef __GENKSYMS__\n'
       '\tu64 android_kabi_reserved5;\n'
       '\tu64 android_kabi_reserved6;\n'
       '#else\n'
       '\tunion {\n'
       '\t\tstruct sysv_shm sysvshm;\n'
       '\t\tstruct { u64 android_kabi_reserved5; u64 android_kabi_reserved6; };\n'
       '\t};\n'
       '#endif\n')
assert old in s2, 'reserve 4-6 not found'
s2 = s2.replace(old, new)
open(p, 'w').write(s2)
print('SYSVIPC kABI patch applied')
