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

"""Kenwood TK-x180 and NX series operator selectable tones."""

import os

from tests.unit import base
from chirp import directory

IMG = os.path.join(os.path.dirname(__file__), '..', 'images',
                   'Kenwood_NX-800.img')


class TestOperatorSelectableTones(base.BaseTest):
    def test_non_standard_tone_does_not_break_settings(self):
        radio = directory.get_radio_by_image(IMG)
        # 101.0 Hz is not in the standard tone list
        radio._memobj.ost_tones[0].rxtone = 1010
        ost = radio.get_settings()['ost']['ost0']
        self.assertEqual('101.0', str(ost['rxtone0'].value))
