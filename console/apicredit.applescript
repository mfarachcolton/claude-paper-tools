-- The billing page loads only while its tab is in front (2027-01-01), so this brings it forward briefly and then puts
-- the previous tab back. It does nothing while someone is working in Safari.
set billing to "https://platform.claude.com/spending/billing"
set frontApp to do shell script "/usr/bin/lsappinfo info -only name $(/usr/bin/lsappinfo front)"
set idleSeconds to (do shell script "/usr/sbin/ioreg -c IOHIDSystem -r -d 1 | /usr/bin/awk '/\"HIDIdleTime\"/ {print int($NF/1000000000); exit}'") as integer
if frontApp contains "\"Safari\"" and idleSeconds < 20 then return "SAFARI IN USE"
tell application "Safari"
	set found to missing value
	set cw to missing value
	set consoleWindow to missing value
	repeat with w in windows
		try
			repeat with t in tabs of w
				set u to URL of t
				if u starts with "https://platform.claude.com/" then
					set found to t
					set cw to w
				else if u starts with "http://localhost:8790" then
					set consoleWindow to w
				end if
			end repeat
		end try
	end repeat
	if found is missing value then
		if consoleWindow is missing value then return "NO CONSOLE WINDOW"
		set cw to consoleWindow
		set oldTab to current tab of cw
		set found to make new tab at end of tabs of cw with properties {URL:billing}
	else
		set oldTab to current tab of cw
		set URL of found to billing
	end if
	set txt to ""
	try
		delay 2
		set current tab of cw to found
		repeat 15 times
			delay 1
			try
				set txt to do JavaScript "document.body ? document.body.innerText : ''" in found
			end try
			if txt contains "Invoice history" or txt contains "Continue with email" then exit repeat
		end repeat
	end try
	set current tab of cw to oldTab
	return txt
end tell
