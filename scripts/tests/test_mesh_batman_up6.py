"""Host regression for a prepared backports tree. See docs/mesh-batman-up6.md."""
import subprocess
import sys
import tempfile
from pathlib import Path


def function(source, signature):
    start = source.index(signature + "(")
    return source[start:source.index("\n}", start) + 2] + "\n"


# Model only the kernel facilities used by the extracted functions. The
# classifier stub accepts the explicit UP range used by batman-adv.
STUBS = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <string.h>
#include <arpa/inet.h>
#include <linux/if_ether.h>
#include <linux/batadv_packet.h>
typedef uint8_t u8;
typedef uint16_t u16;
struct sk_buff { u8 *data; unsigned len, priority; u16 protocol; };
struct ieee80211_hdr { u16 frame_control; u8 addr1[6], qos[2]; };
struct ieee80211_tx_info { unsigned flags; };
struct ieee80211_sub_if_data {
    struct { int type; } vif;
    u16 control_port_protocol, noack_map;
};
struct sta_info { struct { bool wme; } sta; };
struct mac80211_qos_map { int qos_map; };
static struct ieee80211_tx_info info_buf;
#define READ_ONCE(x) (x)
#define NL80211_IFTYPE_MESH_POINT 7
#define NL80211_IFTYPE_OCB 8
#define IEEE80211_AC_BE 2
#define IEEE80211_AC_VO 0
#define skb_get_hash(s) ((void)0)
#define rcu_dereference(x) NULL
#define is_multicast_ether_addr(a) ((a)[0] & 1)
#define is_broadcast_ether_addr(a) (!memcmp(a, "\xff\xff\xff\xff\xff\xff", 6))
#define skb_header_pointer(s,o,n,tmp) ((s)->len >= (o)+(n) ? (void *)((s)->data+(o)) : NULL)
#define cfg80211_classify8021d(s,q) ((s)->priority - 256)
#define ieee80211_downgrade_queue(d,t,s) ((s)->priority == 6 ? IEEE80211_AC_VO : IEEE80211_AC_BE)
#define IEEE80211_SKB_CB(s) (&info_buf)
#define IEEE80211_TX_CTL_INJECTED 1
#define IEEE80211_TX_CTL_NO_ACK 2
#define IEEE80211_QOS_CTL_TAG1D_MASK 7
#define IEEE80211_QOS_CTL_TID_MASK 15
#define IEEE80211_QOS_CTL_ACK_POLICY_MASK 0x60
#define IEEE80211_QOS_CTL_ACK_POLICY_NOACK 0x20
#define IEEE80211_QOS_CTL_RSPI 0x0400
#define IEEE80211_QOS_CTL_MESH_PS_LEVEL 0x0200
#define IEEE80211_QOS_CTL_MESH_CONTROL_PRESENT 0x0100
#define ieee80211_is_data_qos(fc) true
#define ieee80211_is_qos_nullfunc(fc) false
#define ieee80211_get_qos_ctl(h) ((h)->qos)
#define ieee80211_vif_is_mesh(v) ((v)->type == NL80211_IFTYPE_MESH_POINT)
#define BIT(n) (1U << (n))
"""

CASES = r"""
int main(void)
{
    u8 packet[ETH_HLEN + sizeof(struct batadv_bcast_packet)] = {0};
    memset(packet, 0xff, ETH_ALEN);
    packet[ETH_HLEN] = BATADV_BCAST;
    packet[ETH_HLEN+1] = BATADV_COMPAT_VERSION;
    struct ieee80211_sub_if_data mesh = {.vif.type = NL80211_IFTYPE_MESH_POINT};
    struct sk_buff skb = {packet, sizeof(packet), 262, htons(ETH_P_BATMAN)};
    assert(ieee80211_select_queue(&mesh, NULL, &skb) == IEEE80211_AC_VO);
    assert(skb.priority == 6);
    mesh_batman_up6 = false;
    skb.priority = 262;
    assert(ieee80211_select_queue(&mesh, NULL, &skb) == IEEE80211_AC_BE);
    assert(skb.priority == 0);
    mesh_batman_up6 = true;
    for (unsigned p = 0; p <= 264; ++p) {
        skb.priority = p;
        int ac = ieee80211_select_queue(&mesh, NULL, &skb);
        assert(ac == (p == 262 ? IEEE80211_AC_VO : IEEE80211_AC_BE));
        assert(skb.priority == (p == 262 ? 6 : 0));
    }
    skb.priority = 262;
    assert(ieee80211_select_queue(&mesh, NULL, &skb) == IEEE80211_AC_VO);
    struct ieee80211_hdr hdr = {.addr1 = {0xff,0xff,0xff,0xff,0xff,0xff}};
    skb.data = (u8 *)&hdr;
    ieee80211_set_qos_hdr(&mesh, &skb);
    assert(hdr.qos[0] == (6 | IEEE80211_QOS_CTL_ACK_POLICY_NOACK));
    assert(hdr.qos[1] == 1 && (info_buf.flags & IEEE80211_TX_CTL_NO_ACK));
    skb.data = packet;
#define CHECK_BE() do { \
    skb.priority = 262; \
    assert(ieee80211_select_queue(&mesh, NULL, &skb) == IEEE80211_AC_BE); \
    assert(skb.priority == 0); \
} while (0)
    skb.len--;
    CHECK_BE();
    skb.len++;
    packet[ETH_HLEN] = BATADV_IV_OGM;
    CHECK_BE();
    packet[ETH_HLEN] = BATADV_BCAST;
    packet[ETH_HLEN+1]++;
    CHECK_BE();
    packet[ETH_HLEN+1]--;
    skb.protocol = htons(ETH_P_IP);
    CHECK_BE();
    skb.protocol = htons(ETH_P_BATMAN);
    mesh.vif.type = 2;
    CHECK_BE();
    mesh.vif.type = NL80211_IFTYPE_MESH_POINT;
    packet[0] = 1;
    CHECK_BE();
    packet[0] = 2;
    for (int enabled = 0; enabled <= 1; enabled++) {
        mesh_batman_up6 = enabled;
        skb.priority = 262;
        assert(ieee80211_select_queue(&mesh, NULL, &skb) == IEEE80211_AC_VO);
        assert(skb.priority == 6);
    }
}
"""


def main(tree):
    wme = (tree / "net/mac80211/wme.c").read_text()
    setting = next(line for line in wme.splitlines()
                   if line.startswith("static bool mesh_batman_up6"))
    source = STUBS + setting + "\n" + "".join(function(wme, name) for name in (
        "static bool ieee80211_mesh_batman_up6",
        "u16 ieee80211_select_queue",
        "void ieee80211_set_qos_hdr",
    )) + CASES
    with tempfile.TemporaryDirectory() as directory:
        exe = Path(directory) / "up6"
        subprocess.run(["cc", "-std=c11", "-x", "c", "-", "-o", exe],
                       input=source, text=True, check=True)
        subprocess.run([exe], check=True)
    print("PASS: mesh UP6 selection, exclusions, QoS header and group no-ACK")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
