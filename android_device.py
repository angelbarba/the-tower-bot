import subprocess as sp
from ppadb.client import Client as AdbClient
from PIL import Image
import io

sp.run(['adb', 'kill-server'], stdout=sp.PIPE)
sp.run(['adb', 'devices'], stdout=sp.PIPE)

class AndroidDevice:
    def __init__(self, device_id):
        self.device_id = device_id
        adb = AdbClient()
        self.device = adb.device(device_id)

    def capture(self):
        result = sp.run(
            ['adb', '-s', self.device_id, 'exec-out', 'screencap', '-p'],
            capture_output=True
        )
        if not result.stdout:
            return None
        im_bytes = io.BytesIO(result.stdout)
        im = Image.open(im_bytes)
        return im

    def tap_xy(self, x, y):
        sp.run(['adb', '-s', self.device_id, 'shell', 'input', 'tap', str(x), str(y)])

    def tap_point(self, point):
        self.tap_xy(point[0], point[1])

    def swipe_xy(self, x1, y1, x2, y2, duration):
        sp.run(['adb', '-s', self.device_id, 'shell', 'input', 'swipe',
                str(x1), str(y1), str(x2), str(y2), str(duration)])

    def swipe_point(self, p1, p2, duration):
        self.swipe_xy(p1[0], p1[1], p2[0], p2[1], duration)

    def back(self):
        sp.run(['adb', '-s', self.device_id, 'shell', 'input', 'keyevent', '4'])

    def get_top_activity_package(self):
        result = sp.run(
            ['adb', '-s', self.device_id, 'shell', 'dumpsys', 'activity', 'activities'],
            capture_output=True, text=True
        )
        for line in result.stdout.splitlines():
            if 'mResumedActivity' in line:
                parts = line.strip().split()
                for part in parts:
                    if '/' in part and 'com.' in part:
                        return part.split('/')[0]
        return None
