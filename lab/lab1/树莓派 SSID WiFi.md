**通过编辑 wpa_supplicant.conf 文件，树莓派可以在启动时自动连接指定的 WiFi 网络。**
# 文件位置与创建

1. **无屏幕/键盘配置**：在未启动树莓派的情况下，将刷好系统的 SD 卡插入电脑，在 **boot 分区**（即 `/boot` 目录）下新建 `wpa_supplicant.conf` 文件，树莓派启动后会自动移动到 `/etc/wpa_supplicant/` 并应用配置。
2. **已启动树莓派**：可以直接编辑 `/etc/wpa_supplicant/wpa_supplicant.conf` 文件，通过命令行或图形界面修改网络信息。

WPA/WPA2 加密 WiFi
```config
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1
country=CN
network={
    ssid="YourWiFiName"
    psk="YourWiFiPassword"
    key_mgmt=WPA-PSK
    priority=1
}
```

- ssid：WiFi 名称
- psk：WiFi 密码（至少 8 个字符）
- key_mgmt：密钥管理方式，家庭路由通常为 WPA-PSK，企业路由可能为 WPA-EAP
- priority：优先级，数字越小优先级越高
- country：地区码，例如中国大陆为 CN