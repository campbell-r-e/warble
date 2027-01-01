# Copyright 2026 Campbell Reed
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""Baofeng GT-18 memory encoding (no hardware)."""

import os

from tests.unit import base
from chirp import chirp_common, memmap
from chirp.drivers import baofeng_gt18

IMG = os.path.join(os.path.dirname(__file__), '..', 'images',
                   'Baofeng_GT-18.img')
RECORD = 16


class TestGT18(base.BaseTest):
    def setUp(self):
        super().setUp()
        with open(IMG, 'rb') as f:
            data = f.read()[:baofeng_gt18.BaofengGT18._memsize]
        self.radio = baofeng_gt18.BaofengGT18(None)
        self.radio._mmap = memmap.MemoryMapBytes(data)
        self.radio.process_mmap()

    def _record(self, number):
        start = (number - 1) * RECORD
        return self.radio._mmap.get_packed()[start:start + RECORD]

    def test_channel_bytes(self):
        mem = self.radio.get_memory(1)
        mem.tmode = 'Cross'
        mem.cross_mode = 'Tone->DTCS'
        mem.rtone = 103.5
        mem.rx_dtcs = 23
        mem.dtcs_polarity = 'NR'
        mem.skip = 'S'
        self.radio.set_memory(mem)
        # rx freq, tx freq (both lbcd), rx tone, tx tone, flags, unused
        self.assertEqual(bytes.fromhex(
            '50622546' '50622546' '17c0' '3510' '1c' '000000'),
            self._record(1))

    def test_noaa_skip_is_stored(self):
        before = self._record(23)
        for skip, flags in (('S', 0x14), ('', 0x04)):
            mem = self.radio.get_memory(23)
            self.assertNotIn('skip', mem.immutable)
            mem.skip = skip
            # What the CLI and other callers check before writing
            self.radio.check_set_memory_immutable_policy(
                self.radio.get_memory(23), mem.dupe())
            self.radio.set_memory(mem)
            self.assertEqual(skip, self.radio.get_memory(23).skip)
            self.assertEqual(before[:12] + bytes([flags]) + before[13:],
                             self._record(23))

    def test_blank_noaa_record_is_left_blank(self):
        self.radio._memobj.memory[22].set_raw(b'\xff' * RECORD)
        mem = self.radio.get_memory(23)
        self.assertEqual(162550000, mem.freq)
        self.assertIn('skip', mem.immutable)
        self.radio.set_memory(mem)
        self.assertEqual(b'\xff' * RECORD, self._record(23))

    def test_weather_channels_are_in_range(self):
        for number in range(23, 33):
            mem = self.radio.get_memory(number)
            errors = chirp_common.split_validation_msgs(
                self.radio.validate_memory(mem))[1]
            self.assertEqual([], errors, mem.freq)
