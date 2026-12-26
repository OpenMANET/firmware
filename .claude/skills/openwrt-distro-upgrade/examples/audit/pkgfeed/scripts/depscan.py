#!/usr/bin/python3 -I
# Static scan: external commands and absolute paths used by in-scope scripts in a 1.10 image, checked against the 1.10 and 1.9 roots.
import os, re, sys
r110, r19, listfile, img = sys.argv[1:5]
KW = set("""if then else elif fi for while until do done case esac in function return exit local export set unset shift eval exec trap
 echo printf read test [ [[ : . source cd true false wait break continue command type kill umask getopts let readonly times ulimit alias
 config_load config_get config_get_bool config_set config_foreach config_list_foreach board_name json_load json_get_var json_get_vars json_select
 json_get_keys json_init json_add_string json_add_object json_close_object json_dump json_add_array json_close_array json_add_int json_add_boolean
 json_get_type json_cleanup json_load_file json_for_each_item json_is_a json_get_values json_add_null
 procd_open_instance procd_close_instance procd_set_param procd_append_param procd_add_reload_trigger procd_open_trigger procd_close_trigger
 procd_add_interface_trigger procd_add_jail procd_add_jail_mount procd_add_jail_mount_rw procd_send_signal procd_add_raw_trigger procd_running procd_add_validation procd_add_config_trigger procd_set_config_changed
 uci_get uci_set uci_commit uci_add uci_remove uci_add_list uci_load_validate uci_validate_section uci_get_state uci_set_state uci_toggle_state uci_revert_state
 network_get_device network_get_ipaddr network_is_up network_flush_cache network_get_subnet network_get_ipaddrs network_get_physdev network_find_wan
 ucidef_set_interface_lan ucidef_set_interface_wan ucidef_set_interfaces_lan_wan ucidef_set_interface board_config_update board_config_flush ucidef_set_led_netdev ucidef_set_interface_macaddr ucidef_set_network_device_mac ucidef_set_label_macaddr
 proto_config_add_string proto_config_add_int proto_config_add_boolean proto_config_add_array proto_init_update proto_send_update proto_add_dynamic_defaults proto_set_keep proto_add_data proto_close_data proto_setup_failed proto_set_available proto_notify_error proto_block_restart proto_run_command proto_kill_command add_protocol
 logger_wrapper boot_hook_add boot_run_hook service_started service_stopped rc_procd start stop restart reload enable disable enabled running status
 default_prerm default_postinst append prepend list_contains insert_modules lock include find_config fatal ubus_call
 """.split())
PATHS=("bin","sbin","usr/bin","usr/sbin")
def has(root, cmd):
    if cmd.startswith("/"):
        return os.path.lexists(root+cmd)
    return any(os.path.lexists(os.path.join(root,d,cmd)) for d in PATHS)
funcdef=re.compile(r'^\s*(?:function\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(\)')
cmdpos=re.compile(r'(?:^|[;|&]\s*|\$\(\s*|`\s*|\b(?:if|then|else|elif|do|while|until|!)\s+|\|\|\s*|&&\s*|\bxargs\s+(?:-\S+\s+)*)([A-Za-z_./][A-Za-z0-9_./+-]*)')
abspath=re.compile(r'(?<![A-Za-z0-9_$.{}])(/(?:etc|usr|lib|bin|sbin|www|rom)/[A-Za-z0-9_./+-]*[A-Za-z0-9_+-])')
out=[]
for line in open(listfile, errors="replace"):
    parts=line.rstrip("\n").split("\t")
    if len(parts)<4: continue
    i,p,f=parts[0],parts[1],parts[2]
    if i!=img: continue
    path=r110+f
    try: txt=open(path,errors="replace").read()
    except Exception: continue
    first=txt.split("\n",1)[0]
    isucode = f.endswith("meshvisualizer") or "ucode" in first
    is_sh = first.startswith("#!") and ("sh" in first) or "/uci-defaults/" in f or "/board.d/" in f or "/preinit/" in f or "/hotplug.d/" in f or "/netifd/proto/" in f or "/libexec/" in f or first.startswith("#/bin/sh")
    if not is_sh and not isucode and "lua" not in first: continue
    funcs=set(); cmds={}; paths={}
    body=[]
    heredoc=None
    for n,l in enumerate(txt.split("\n"),1):
        s=l.strip()
        if heredoc:
            if s==heredoc: heredoc=None
            continue
        m=re.search(r"<<-?\s*['\"]?([A-Za-z_]+)['\"]?", l)
        if s.startswith("#"): continue
        l2=re.sub(r"(?<!\\)#.*$","",l) if " #" in l else l
        mm=funcdef.match(l2)
        if mm: funcs.add(mm.group(1))
        body.append((n,l2))
        if m and "<<<" not in l: heredoc=m.group(1)
    for n,l in body:
        for ap in abspath.findall(l):
            paths.setdefault(ap,n)
        if isucode or "lua" in first: continue
        # strip quoted strings to reduce false command matches
        l3=re.sub(r'"(?:[^"\\]|\\.)*"', '""', l); l3=re.sub(r"'[^']*'", "''", l3)
        for c in cmdpos.findall(l3):
            if "=" in c: continue
            cmds.setdefault(c,n)
    for c,n in sorted(cmds.items()):
        if c in KW or c in funcs or c.endswith(")") : continue
        if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', c) is None and not c.startswith("/"): continue
        a=has(r110,c); b=has(r19,c)
        if not a: out.append((p,f,n,"CMD",c,"1.10:MISSING","1.9:"+("present" if b else "MISSING")))
    for ap,n in sorted(paths.items()):
        a=os.path.lexists(r110+ap); b=os.path.lexists(r19+ap)
        if not a: out.append((p,f,n,"PATH",ap,"1.10:absent","1.9:"+("present" if b else "absent")))
for o in out: print("\t".join(map(str,(img,)+o)))
