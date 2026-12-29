"""Offline checks for the playback channel badge, independent of the library artwork."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
XML = ROOT / 'xml'


class PlaybackLayout(unittest.TestCase):
    def test_seek_badge(self):
        exp = ET.parse(XML / 'Includes.xml').find("expression[@name='video_audio_6_0']").text
        self.assertTrue(exp.startswith('Integer.IsEqual(VideoPlayer.AudioChannels,6) + ['))
        self.assertEqual(exp.split(' + [')[1][:-1].split(' | '), [
            f'String.IsEqual(VideoPlayer.AudioChannelLayout,{name})'
            for name in ('6.0', 'hexagonal', '6.0(front)')])
        seek = ET.parse(XML / 'DialogSeekBar.xml')
        group, = [g for g in seek.iter('control') if g.findtext('visible') == '$EXP[video_audio_6_0]']
        self.assertEqual(group.findtext('control/label'), '6.0')
        self.assertEqual(group.find('include/param').get('value'), 'flags/flag.png')
        flag, = [f for f in seek.iter('include') if any('VideoPlayer.AudioChannels,' in
                 p.get('value', '') for p in f.findall('param'))]
        self.assertEqual(flag.find("param[@name='visible']").get('value'),
                         '!String.IsEmpty(VideoPlayer.AudioChannels) + !$EXP[video_audio_6_0]')

    def test_player_info(self):
        dialog = (XML / 'DialogPlayerProcessInfo.xml').read_text()
        variables = ET.parse(XML / 'Variables.xml')
        name, = re.findall(r'\$VAR\[(PlayingAudioChannelsVar|AudioChannels1Var|AudioChannelsPlayVar)\b',
                           dialog)
        values = variables.findall(f"variable[@name='{name}']/value")
        six, = [v for v in values if v.get('condition') == '$EXP[video_audio_6_0]']
        self.assertEqual(six.text, '6.0')
        fallback = '$INFO[VideoPlayer.AudioChannels]' if name == 'PlayingAudioChannelsVar' else '5.1'
        self.assertIn(fallback, [v.text for v in values[values.index(six)+1:]])
