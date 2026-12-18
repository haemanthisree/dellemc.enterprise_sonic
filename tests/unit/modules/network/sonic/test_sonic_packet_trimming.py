from __future__ import absolute_import, division, print_function

__metaclass__ = type

from ansible_collections.dellemc.enterprise_sonic.tests.unit.compat.mock import (
    patch,
)
from ansible_collections.dellemc.enterprise_sonic.plugins.modules import (
    sonic_packet_trimming,
)
from ansible_collections.dellemc.enterprise_sonic.tests.unit.modules.utils import (
    set_module_args,
)
from .sonic_module import TestSonicModule


class TestSonicPacketTrimmingModule(TestSonicModule):
    module = sonic_packet_trimming

    @classmethod
    def setUpClass(cls):
        cls.mock_facts_edit_config = patch(
            "ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.facts.packet_trimming.packet_trimming.edit_config"
        )
        cls.mock_config_edit_config = patch(
            "ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.config.packet_trimming.packet_trimming.edit_config"
        )
        cls.mock_utils_edit_config = patch(
            "ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.utils.utils.edit_config"
        )
        cls.mock_get_interface_naming_mode = patch(
            "ansible_collections.dellemc.enterprise_sonic.plugins.module_utils.network.sonic.utils.utils.get_device_interface_naming_mode"
        )
        cls.fixture_data = cls.load_fixtures('sonic_packet_trimming.yaml')

    def setUp(self):
        super(TestSonicPacketTrimmingModule, self).setUp()
        self.facts_edit_config = self.mock_facts_edit_config.start()
        self.config_edit_config = self.mock_config_edit_config.start()
        self.facts_edit_config.side_effect = self.facts_side_effect
        self.config_edit_config.side_effect = self.config_side_effect
        self.get_interface_naming_mode = self.mock_get_interface_naming_mode.start()
        self.get_interface_naming_mode.return_value = 'native'
        self.utils_edit_config = self.mock_utils_edit_config.start()
        self.utils_edit_config.side_effect = self.config_side_effect

    def tearDown(self):
        super(TestSonicPacketTrimmingModule, self).tearDown()
        self.mock_facts_edit_config.stop()
        self.mock_config_edit_config.stop()
        self.mock_get_interface_naming_mode.stop()
        self.mock_utils_edit_config.stop()

    def run_case(self, name, changed=True):
        set_module_args(self.fixture_data[name]['module_args'])
        self.initialize_facts_get_requests(self.fixture_data[name]['existing_packet_trimming_config'])
        self.initialize_config_requests(self.fixture_data[name]['expected_config_requests'])
        result = self.execute_module(changed=changed)
        self.validate_config_requests(requests_sorted=True)
        return result

    def run_failed_case(self, name):
        set_module_args(self.fixture_data[name]['module_args'])
        self.initialize_facts_get_requests(self.fixture_data[name]['existing_packet_trimming_config'])
        self.initialize_config_requests([])
        result = self.execute_module(failed=True)
        self.validate_config_requests()
        return result

    def test_sonic_packet_trimming_merged_01(self):
        self.run_case('merged_01')

    def test_sonic_packet_trimming_merged_02(self):
        self.run_case('merged_02')

    def test_sonic_packet_trimming_merged_no_change(self):
        result = self.run_case('merged_no_change', changed=False)
        self.assertEqual(result['commands'], [])

    def test_sonic_packet_trimming_merged_invalid_dscp(self):
        result = self.run_failed_case('merged_invalid_dscp')
        self.assertIn("Invalid dscp_value '64'", result['msg'])

    def test_sonic_packet_trimming_merged_invalid_queue(self):
        result = self.run_failed_case('merged_invalid_queue')
        self.assertIn("Invalid queue_index 'static'", result['msg'])

    def test_sonic_packet_trimming_merged_invalid_tc(self):
        result = self.run_failed_case('merged_invalid_tc')
        self.assertIn("Invalid tc_value '256'", result['msg'])

    def test_sonic_packet_trimming_replaced_01(self):
        self.run_case('replaced_01')

    def test_sonic_packet_trimming_overridden_01(self):
        self.run_case('overridden_01')

    def test_sonic_packet_trimming_overridden_no_change(self):
        self.run_case('overridden_no_change', changed=False)

    def test_sonic_packet_trimming_deleted_01(self):
        result = self.run_case('deleted_01')
        self.assertEqual(result['commands'], [{'size': 256, 'state': 'deleted'}])

    def test_sonic_packet_trimming_deleted_02(self):
        self.run_case('deleted_02')

    def test_sonic_packet_trimming_deleted_all(self):
        self.run_case('deleted_all')

    def test_sonic_packet_trimming_deleted_no_change(self):
        self.run_case('deleted_no_change', changed=False)

    def test_sonic_packet_trimming_merged_check_mode(self):
        set_module_args(dict(self.fixture_data['merged_02']['module_args'], _ansible_check_mode=True))
        self.initialize_facts_get_requests(self.fixture_data['merged_02']['existing_packet_trimming_config'])
        self.initialize_config_requests([])
        result = self.execute_module(changed=True)
        self.assertEqual(result['after_generated'], {'size': 256, 'dscp_value': 'from-tc', 'queue_index': 'dynamic'})
