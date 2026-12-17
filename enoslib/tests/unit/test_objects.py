from enoslib.docker import DockerHost
from enoslib.local import LocalHost
from enoslib.objects import DefaultNetwork, Host, HostsView, IPAddress, NetDevice, Roles

from . import EnosTest


class TestRoles(EnosTest):
    def test_roles(self):
        r = Roles()
        initial_id = id(r)

        r["a"] = [Host("1.2.3.4")]
        self.assertCountEqual([Host("1.2.3.4")], r["a"])
        self.assertEqual(initial_id, id(r), "Insertion doesn't change the id")

        r = Roles()
        initial_id = id(r)

        r["a"] += [Host("1.2.3.4"), Host("1.2.3.5")]
        self.assertCountEqual([Host("1.2.3.4"), Host("1.2.3.5")], r["a"])
        self.assertEqual(
            initial_id, id(r), "Extending a key doesn't change the id of the Roles"
        )

        view_id = id(r["a"])
        r["a"] += [Host("1.2.3.6")]
        self.assertCountEqual(
            [Host("1.2.3.4"), Host("1.2.3.5"), Host("1.2.3.6")], r["a"]
        )
        self.assertEqual(view_id, id(r["a"]), "View's ids aren't changed when using +=")

        r = Roles()

        r["a"] += [Host("1.2.3.4"), Host("1.2.3.5")]
        view_id = id(r["a"])
        r["a"].extend([Host("1.2.3.6")])
        self.assertCountEqual(
            [Host("1.2.3.4"), Host("1.2.3.5"), Host("1.2.3.6")], r["a"]
        )
        self.assertEqual(
            view_id, id(r["a"]), "View's id aren't changed when using extend"
        )

        r["a"] += [Host("1.2.3.4"), Host("1.2.3.5")]
        view_id = id(r["a"])
        r["a"].add(Host("1.2.3.6"))
        self.assertCountEqual(
            [Host("1.2.3.4"), Host("1.2.3.5"), Host("1.2.3.6")], r["a"]
        )
        self.assertEqual(view_id, id(r["a"]), "View's id aren't changed when using add")

        r["a"] += [Host("1.2.3.4"), Host("1.2.3.5")]
        view_id = id(r["a"])
        r["a"].append(Host("1.2.3.6"))
        self.assertCountEqual(
            [Host("1.2.3.4"), Host("1.2.3.5"), Host("1.2.3.6")], r["a"]
        )
        self.assertEqual(
            view_id, id(r["a"]), "View's id aren't changed when using append"
        )

    def test_roles_init_with_duplicates(self):
        r = Roles(tag1=[Host("1.2.3.4"), Host("1.2.3.5")], tag2=[Host("1.2.3.4")])

        self.assertCountEqual([Host("1.2.3.4")], r["tag1"] & r["tag2"])
        self.assertCountEqual([Host("1.2.3.5")], r["tag1"] - r["tag2"])
        self.assertCountEqual([Host("1.2.3.5")], r["tag1"] ^ r["tag2"])

    def test_roles__add__(self):
        r1 = Roles()
        r1["a"] = [Host("1.2.3.4")]
        id_r1 = id(r1)
        id_r1_a = id(r1["a"])
        r2 = Roles()
        r2["a"] = [Host("1.2.3.5")]

        r1 += r2
        self.assertCountEqual([Host("1.2.3.4"), Host("1.2.3.5")], r1["a"])
        self.assertEqual(id_r1, id(r1), "Roles' id is mutated in place when using +=")
        self.assertEqual(
            id_r1_a,
            id(r1["a"]),
            "Values' id is mutated in place when using += on roles",
        )

    def test_roles__iadd__(self):
        r1 = Roles()
        r1["a"] = [Host("1.2.3.4")]
        id_r1 = id(r1)
        id_r1_a = id(r1["a"])
        r2 = Roles()
        r2["a"] = [Host("1.2.3.5")]

        r1 += r2
        self.assertCountEqual([Host("1.2.3.4"), Host("1.2.3.5")], r1["a"])
        self.assertEqual(id_r1, id(r1), "Roles' id is mutated in place when using +=")
        self.assertEqual(
            id_r1_a,
            id(r1["a"]),
            "Values' id is mutated in place when using += on roles",
        )

    def test_roles_extend(self):
        r1 = Roles()
        r1["a"] = [Host("1.2.3.4")]
        id_r1 = id(r1)
        id_r1_a = id(r1["a"])
        r2 = Roles()
        r2["a"] = [Host("1.2.3.5")]

        r1.extend(r2)
        self.assertCountEqual([Host("1.2.3.4"), Host("1.2.3.5")], r1["a"])
        self.assertEqual(id_r1, id(r1), "Roles' id is mutated in place when using +=")
        self.assertEqual(
            id_r1_a,
            id(r1["a"]),
            "Values' id is mutated in place when using += on roles",
        )

    def test_hostview(self):
        hs1 = HostsView([Host("1.2.3.4")])
        self.assertCountEqual([Host("1.2.3.4")], hs1)

        hs2 = HostsView([Host("1.2.3.5")])
        hs = hs1 + hs2
        self.assertCountEqual([Host("1.2.3.4"), Host("1.2.3.5")], hs)

        hs.remove(Host("1.2.3.4"))
        self.assertCountEqual([Host("1.2.3.5")], hs)


class TestEqHosts(EnosTest):
    @staticmethod
    def _make_host(extra={}):
        return Host(
            address="1.2.3.4",
            alias="foo",
            user="foo",
            keyfile="file://foo.id_rsa",
            port=22,
            extra=extra,
        )

    def test__hash(self):
        self.assertEqual(
            Host("1.2.3.4").__hash__(),
            Host("1.2.3.4").__hash__(),
            "Hosts have the same hash because we can "
            "SSH on each of them in the same manner",
        )

        self.assertNotEqual(
            Host("1.2.3.4").__hash__(),
            Host("1.2.3.5").__hash__(),
            "Hosts should not have the same hash because we "
            "cannot SSH on each of them in the same manner",
        )

        h1 = TestEqHosts._make_host()
        h2 = TestEqHosts._make_host(extra={"extra_ip": "5.6.7.8"})
        self.assertEqual(
            h1.__hash__(),
            h2.__hash__(),
            "Hosts have the same hash because we can "
            "SSH on each of them in the same manner "
            "(we do not look at `extra` for SSH)",
        )

        h1 = TestEqHosts._make_host()
        h2 = TestEqHosts._make_host()
        h2.net_devices = {NetDevice(name="eth0")}
        self.assertEqual(
            h1.__hash__(),
            h2.__hash__(),
            "Hosts have the same hash because we can "
            "SSH on each of them in the same manner "
            "(we do not look at `extra_devices` for SSH)",
        )

    def test__extra(self):
        extra1 = {"extra_ip": "5.6.7.8"}
        extra2 = {"extra_ip": "5.6.7.8"}

        h1 = TestEqHosts._make_host(extra1)
        h2 = TestEqHosts._make_host(extra1)
        self.assertEqual(h1, h2)

        h1 = TestEqHosts._make_host(extra1)
        h2 = TestEqHosts._make_host(extra2)
        self.assertEqual(
            h1, h2, "Hosts with an extra object with the same values are equivalent"
        )

        h1 = TestEqHosts._make_host(extra1)
        extra1.update(extra_ip="1.2.3.4")
        h2 = TestEqHosts._make_host(extra1)
        self.assertNotEqual(h1, h2, "Extra is not shared across Hosts")

    def test_get_set_extra(self):
        extra = {"original_key": "original_value"}
        h = TestEqHosts._make_host(extra)
        self.assertDictEqual(extra, h.get_extra())

        h.set_extra(original_key="new_value")
        self.assertDictEqual({"original_key": "new_value"}, h.get_extra())

        h.reset_extra()
        self.assertDictEqual(extra, h.get_extra())

        self.assertDictEqual(
            {"original_key": "new_value"},
            h.set_extra(original_key="new_value").get_extra(),
        )

        self.assertDictEqual(extra, h.reset_extra().get_extra())

    def test_dont_remove_special_host(self):
        localhost = LocalHost()
        extra = dict(ansible_connection="local")
        self.assertDictEqual(extra, localhost.get_extra())
        self.assertDictEqual(extra, localhost.reset_extra().get_extra())

        docker = DockerHost("test", "container", Host("1.2.3.4"))
        extra = dict(
            ansible_connection="docker",
            ansible_docker_extra_args="-H ssh://1.2.3.4",
            mitogen_via="1.2.3.4",
        )
        self.assertDictEqual(extra, docker.get_extra())
        self.assertDictEqual(extra, docker.reset_extra().get_extra())


class TestFilterAddresses(EnosTest):
    def test_filter_addresses(self):
        h1 = Host("1.2.3.4")
        self.assertCountEqual(
            [], h1.filter_addresses(), "No device attached means" "No address to get"
        )

        h1 = Host("1.2.3.4")
        h1.net_devices = {NetDevice(name="eth0", addresses=set())}
        self.assertCountEqual(
            [],
            h1.filter_addresses(),
            "One device attached but no address" "No address to get",
        )

        h1 = Host("1.2.3.4")
        address = IPAddress("1.2.3.4", None)
        h1.net_devices = {NetDevice(name="eth0", addresses={address})}
        self.assertCountEqual(
            [],
            h1.filter_addresses(),
            "One device attached with one address but no network attached"
            "No address to get",
        )
        self.assertCountEqual(
            [address],
            h1.filter_addresses(include_unknown=True),
            "One device attached with one address but no network attached"
            "One address to get if include_unknown=True",
        )

        h1 = Host("1.2.3.4")
        address = IPAddress("1.2.3.4", DefaultNetwork(address="1.2.3.0/24"))
        h1.net_devices = {NetDevice(name="eth0", addresses={address})}
        self.assertCountEqual(
            [address],
            h1.filter_addresses(),
            "One device attached with one address and a known network"
            "One address to get",
        )

        h1 = Host("1.2.3.4")
        network = DefaultNetwork(address="1.2.3.0/24")
        address = IPAddress("1.2.3.4", network)
        h1.net_devices = {NetDevice(name="eth0", addresses={address})}
        self.assertCountEqual(
            [address],
            h1.filter_addresses([network]),
            "One device attached with one address and a known network"
            "One address to get (not filtered out)",
        )

        h1 = Host("1.2.3.4")
        network = DefaultNetwork(address="1.2.3.0/24")
        network2 = DefaultNetwork(address="1.2.4.0/24")
        address = IPAddress("1.2.3.4", network)
        h1.net_devices = {NetDevice(name="eth0", addresses={address})}
        self.assertCountEqual(
            [],
            h1.filter_addresses([network2]),
            "One device attached with one address and a known network"
            "No address to get (filtered out)",
        )

        h1 = Host("1.2.3.4")
        network = DefaultNetwork(address="1.2.3.0/24")
        network2 = DefaultNetwork(address="1.2.4.0/24")
        address = IPAddress("1.2.3.4", network)
        address2 = IPAddress("1.2.4.4", network2)
        h1.net_devices = {NetDevice(name="eth0", addresses={address, address2})}
        self.assertCountEqual(
            [address],
            h1.filter_addresses([network]),
            "One device attached with two addresses on two known network"
            "One address to get (one filtered out)",
        )


class RolesOf(EnosTest):
    def test_roles_with_alias(self):
        r = Roles()
        h = Host("test")
        r.add_one(h, ["r1"])
        self.assertCountEqual(["r1"], r.with_alias("test"))
        self.assertCountEqual([], r.with_alias("test-not-found"))

    def test_roles_with_ip_not_synced_info(self):
        r = Roles()
        h = Host("test")
        # not attached to a EnOSlib's network
        r.add_one(h, ["r1"])
        self.assertCountEqual([], r.with_ip("1.2.3.4"))

    def test_roles_with_ip_synced_info(self):
        r = Roles()
        h = Host("test")
        # not attached to a EnOSlib's network
        address = IPAddress("1.2.3.4", None)
        h.net_devices = {NetDevice(name="eth0", addresses={address})}
        r.add_one(h, ["r1"])
        self.assertCountEqual(["r1"], r.with_ip("1.2.3.4"))
        self.assertCountEqual([], r.with_ip("1.2.3.3"))

    def test_roles_with_ip_synced_info_several_devices(self):
        r = Roles()
        h = Host("test")
        # not attached to a EnOSlib's network
        h.net_devices = {
            NetDevice(name="eth0", addresses={IPAddress("1.2.3.4", None)}),
            NetDevice(name="br0", addresses={IPAddress("1.3.2.4", None)}),
        }
        r.add_one(h, ["r1"])

        self.assertCountEqual(["r1"], r.with_ip("1.2.3.4"))
        self.assertCountEqual(["r1"], r.with_ip("1.3.2.4"))

    def test_roles_with_ip_synced_info_several_hosts(self):
        r = Roles()
        h1 = Host("test")
        h1.net_devices = {
            NetDevice(name="eth0", addresses={IPAddress("1.2.3.4", None)})
        }
        r.add_one(h1, ["r1"])

        h2 = Host("test")
        h2.net_devices = {
            NetDevice(name="eth0", addresses={IPAddress("1.2.3.5", None)})
        }
        r.add_one(h2, ["r2"])

        self.assertCountEqual(["r1"], r.with_ip("1.2.3.4"))
        self.assertCountEqual(["r2"], r.with_ip("1.2.3.5"))


class TestDefaultNetworkOrdering(EnosTest):
    def test_sort_mixed_ipv4_ipv6(self):
        v4 = DefaultNetwork(address="192.168.192.0/20")
        v6 = DefaultNetwork(address="2001:660:4406:680::/64")

        self.assertEqual([v4, v6], sorted([v4, v6]))
        self.assertEqual([v4, v6], sorted([v6, v4]))

    def test_sort_same_version(self):
        v4_low = DefaultNetwork(address="10.0.0.0/24")
        v4_high = DefaultNetwork(address="192.168.0.0/24")
        self.assertEqual([v4_low, v4_high], sorted([v4_high, v4_low]))

        v6_low = DefaultNetwork(address="2001:db8:1::/64")
        v6_high = DefaultNetwork(address="2001:db8:2::/64")
        self.assertEqual([v6_low, v6_high], sorted([v6_high, v6_low]))
