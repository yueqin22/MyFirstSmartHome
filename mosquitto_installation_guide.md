# Mosquitto Installation Guide for Ubuntu

This guide provides step-by-step instructions for installing and configuring Mosquitto MQTT broker on Ubuntu, including firewall settings.

## 1. Update System Packages
```bash
# Update package lists
sudo apt update

# Upgrade installed packages
sudo apt upgrade -y
```

## 2. Install Mosquitto
```bash
# Install Mosquitto broker and client packages
sudo apt install mosquitto mosquitto-clients -y

# Verify installation
mosquitto -v
```

## 3. Configure Mosquitto
```bash
# Create a backup of the default configuration
sudo cp /etc/mosquitto/mosquitto.conf /etc/mosquitto/mosquitto.conf.backup

# Edit the configuration file
sudo nano /etc/mosquitto/mosquitto.conf
```

Add or modify the following settings in the configuration file:
```conf
# Basic Configuration
listener 1883
allow_anonymous true

# WebSocket Support (if needed)
listener 9001
protocol websockets

# Logging
log_dest file
log_dest stdout
log_type all
log_timestamp true
```

## 4. Configure Firewall
```bash
# Check if UFW is installed
sudo ufw status

# If not installed, install UFW
sudo apt install ufw -y

# Allow MQTT default port (1883)
sudo ufw allow 1883/tcp

# Allow WebSocket port (9001) if you're using WebSocket
sudo ufw allow 9001/tcp

# Enable firewall
sudo ufw enable

# Verify firewall rules
sudo ufw status
```

## 5. Start and Enable Mosquitto Service
```bash
# Start Mosquitto service
sudo systemctl start mosquitto

# Enable Mosquitto to start on boot
sudo systemctl enable mosquitto

# Check service status
sudo systemctl status mosquitto
```

## 6. Test the Installation
```bash
# Subscribe to a test topic in one terminal
mosquitto_sub -h localhost -t "test/topic"

# Publish a message in another terminal
mosquitto_pub -h localhost -t "test/topic" -m "Hello MQTT!"
```

## 7. Security Considerations (Optional)
```bash
# Create a password file
sudo mosquitto_passwd -c /etc/mosquitto/passwd username

# Update configuration to use password file
sudo nano /etc/mosquitto/mosquitto.conf
```

Add these lines to the configuration:
```conf
# Password file configuration
password_file /etc/mosquitto/passwd
allow_anonymous false
```

## 8. Troubleshooting
```bash
# Check Mosquitto logs
sudo tail -f /var/log/mosquitto/mosquitto.log

# Check service status
sudo systemctl status mosquitto

# Check if ports are listening
sudo netstat -tuln | grep -E '1883|9001'
```

## 9. Uninstallation (if needed)
```bash
# Stop the service
sudo systemctl stop mosquitto

# Remove packages
sudo apt remove mosquitto mosquitto-clients -y

# Remove configuration files
sudo rm -rf /etc/mosquitto

# Remove log files
sudo rm -rf /var/log/mosquitto
```

## Notes:
- Port 1883 is the default MQTT port
- Port 9001 is commonly used for MQTT over WebSocket
- The configuration file is located at `/etc/mosquitto/mosquitto.conf`
- Log files are stored in `/var/log/mosquitto/`
- Service management commands use `systemctl`
- Firewall rules can be modified using `ufw` commands 