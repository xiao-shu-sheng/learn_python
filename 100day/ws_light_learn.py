import wmi

def set_brightness(level):
  # level: 0-100
  c = wmi.WMI(namespace='wmi')
  methods = c.WmiMonitorBrightnessMethods()[0]
  methods.WmiSetBrightness(level, 0)  # 第二个参数通常为超时，传 0 即可

set_brightness(50)