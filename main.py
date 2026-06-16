#
# #!/usr/bin/env python
import subprocess
import re
import optparse
import time
import itertools
import sys

def inputter():
    parser = optparse.OptionParser()
    parser.add_option("-i", "--interface", dest="interface", help="This is used to select the interface")
    parser.add_option("-m", "--Maccaddress", dest="new_mac", help="This is used to input the new MaccAddress")
    parser.add_option("-p","-P","--Permanent", dest="permanent_mac", help="This is used to RESET the MaccAddress")
    parser.add_option("-s","-S","--Show", dest="show_mac", action="store_true", help="This is used to Display the current MAC addresses and interfaces")

    (options, args) = parser.parse_args()

    select_interface = subprocess.check_output(
        ["ls", "/sys/class/net"]
    ).decode().split()
    if options.permanent_mac:
        if options.permanent_mac == "lo":
            parser.error("This Interface is not Allowed,Default MAC Address is 00:00:00:00:00:00")

        if options.permanent_mac not in select_interface:
            parser.error("Interface not found")
    elif options.interface and options.new_mac:
        if options.new_mac and not options.interface:
            parser.error("Ensure you type a recognized  interface with '-i'")

        if options.interface and not options.new_mac:
            parser.error("Ensure you type In MAC address with '-m'")

        if not options.interface or not options.new_mac:
            parser.error("You must use both -i (interface) and -m (MAC)")

        if options.interface not in select_interface:
            parser.error("The typed interface is not found on this device")

        mac_pattern = r"(?i)^([0-9a-f]{2}:){5}[0-9a-f]{2}$"

        if not re.match(mac_pattern, options.new_mac):
            parser.error("Invalid MAC format. Use XX:XX:XX:XX:XX:XX")

    return options

def get_old_mac(options):
    current_old_mac = subprocess.check_output(["ip", "link", "show", options.interface])
    readable_old_mac = current_old_mac.decode()
    old_search_result0= re.search(r"([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}", readable_old_mac)
    old_search_result = old_search_result0.group(0)
    return  old_search_result

def processor (options):

    subprocess.call(["ifconfig",options.interface, "down"])
    subprocess.call(["ifconfig", options.interface,"hw", "ether",options.new_mac])
    subprocess.call(["ifconfig", options.interface, "up"])

def to_check_mac (options) :

    current_mac = subprocess.check_output(["ip", "link", "show", options.interface])
    readable_current_mac = current_mac.decode()
    search_result = re.search(r"([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}",readable_current_mac)
    readable_search_result = search_result.group(0)
    if readable_search_result == options.new_mac:
        print("[+} > MAC Address successfully Changed")
        print (f"New MAC Address >> {readable_search_result}")

    else:
        print("[-] Due to An Error MAC Address was not Change  ")

def printer(old_search_result):
    print(F"Old MAC Address >> {old_search_result}")

def to_reset_permanent_mac(options):
    if options.permanent_mac == "lo" :
        print("This Interface is not allowed,Default 00:00:00:00:00:00")
    else:
        result = subprocess.check_output(["ethtool", "-P", options.permanent_mac])
        readable_result = result.decode()
        pattern = r"([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}"
        match = re.search(pattern, readable_result)
        match_remade = match.group(0)
        if match_remade:
            options.new_mac = match_remade
        else:
            raise ValueError("Could not extract permanent MAC")
        subprocess.call(["ifconfig", options.permanent_mac, "down"])
        subprocess.call(["ifconfig", options.permanent_mac, "hw", "ether", match_remade])
        subprocess.call(["ifconfig", options.permanent_mac, "up"])
        print("[+} >  Permanent MAC Address successfully Reset")
        print(f"Current MAC Address >> {match_remade}")

def MAC_magnet():
    print("\n" + "=" * 50)
    print("         MAC MAGNET - CONFIRMATION")
    print("=" * 50)

    answer = input("Do you want to continue MAC Magnet? (yes/no): ").strip().lower()

    if answer == "yes":
        print("Program starting...")
        print("________________________________________________")
        print("List of previously  Connected NETWORKS(s)")
        print("¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯¯")
        pure_list = subprocess.check_output(
            ["nmcli", "-t", "-f", "NAME", "connection", "show"],
            text=True
        )

        interfaces = [line.strip() for line in pure_list.splitlines() if line.strip()]
        for i, name in enumerate(interfaces, 1):
            print(f"{i}. {name}")
        time.sleep(1)
        print()
        while True:
            access_point = input("[+} Choose Your Preferred Network Access Point  >> ").strip()

            if access_point in interfaces and access_point != "lo":
                break
            else:
                print("Invalid selection. Try again.")
        time.sleep(1)
        print()
        while True:
            mag_mac = input("[+} Choose The MAC address you wish to magnetize  >> ")
            mac_pattern = r"(?i)^([0-9a-f]{2}:){5}[0-9a-f]{2}$"
            print()
            if re.match(mac_pattern, mag_mac):
                break
            else:
                print("Invalid MAC format. Use XX:XX:XX:XX:XX:XX")
        subprocess.call(["nmcli", "connection", "modify", access_point, "802-11-wireless.cloned-mac-address", mag_mac])
        subprocess.call(["nmcli", "radio", "wifi", "off"])
        subprocess.call(["nmcli", "radio", "wifi", "on"])
        print("WIFI Adapter Refreshing", end=" ")

        spinner = itertools.cycle(["|", "/", "-", "\\"])
        end_time = time.time() + 10  # 7 seconds
        while time.time() < end_time:
            sys.stdout.write(next(spinner))
            sys.stdout.flush()
            time.sleep(0.1)
            sys.stdout.write("\b")
        print("\n ✔ MAGNETIZER FINISHED SUCCESSFULLY ✔")
        time.sleep(5)
        print()
        connection_update = subprocess.call(["nmcli", "device", "status"])
        if connection_update:
            print("process successful")


    else:
        print("Program stopped")

def display_MACadresses(options) :
    if options.show_mac :
        result = subprocess.run(
            'for iface in /sys/class/net/*; do echo "$(basename "$iface") $(cat "$iface/address")"; done',
            shell=True,
            capture_output=True,
            text=True
        )

        print(result.stdout)
#
try:
    options = inputter()
    if options.permanent_mac:
        to_reset_permanent_mac(options)

    elif options.interface and options.new_mac:
        processor(options)
        old_search_result = get_old_mac(options)
        to_check_mac(options)
        printer(old_search_result)
    elif options.show_mac:
        display_MACadresses(options)

    else:
        MAC_magnet()

except KeyboardInterrupt:
    print("\n[!] MAC Magnet terminated by user.")
    sys.exit(0)
except PermissionError:
    print ("\nTry Running Programme With Sudo or As ROOT User")



