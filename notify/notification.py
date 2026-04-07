"""Notification core module"""

import os
import sys
import subprocess


def get_icon_path() -> str:
    """Get icon file path"""
    if getattr(sys, 'frozen', False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Notification uses megaphone icon
    png_path = os.path.join(base_path, 'notify_megaphone.png')
    if os.path.exists(png_path):
        return png_path

    return ''


def speak_text(text: str, times: int = 2):
    """
    Speak text using Windows TTS engine

    Args:
        text: Text to speak
        times: Number of times to repeat
    """
    ps_script = f'''
Add-Type -AssemblyName System.Speech
$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer
$text = "{text}"
for ($i = 0; $i -lt {times}; $i++) {{
    $speak.Speak($text)
}}
'''
    try:
        subprocess.run(
            ['powershell', '-Command', ps_script],
            capture_output=True,
            timeout=30
        )
    except Exception as e:
        print(f"TTS failed: {e}")


def send_notification(
    title: str = "Notification",
    message: str = "",
    duration: float = 5.0,
    sound: bool = False,
    icon: bool = True,
    stay: bool = False,
    speak: bool = False
) -> None:
    """
    Send Windows Toast notification

    Args:
        title: Notification title
        message: Notification body text
        duration: Duration in seconds (ignored with stay=True)
        sound: Whether to play notification sound
        icon: Whether to show application icon
        stay: Keep displayed until user dismisses (uses reminder scenario)
        speak: Whether to speak "title + has result" twice
    """
    icon_path = get_icon_path() if icon else ''
    icon_path = icon_path.replace('\\', '/') if icon_path else ''

    # TTS announcement
    if speak:
        speak_text(f"{title}, has result", times=2)

    # Custom PowerShell script with scenario support
    if stay:
        # reminder scenario - can bypass focus assist
        scenario = 'scenario="reminder"'
        duration_str = "long"
    else:
        scenario = ''
        duration_str = "short" if duration <= 5 else "long"

    # Audio settings
    if sound:
        audio_xml = '<audio src="ms-winsoundevent:Notification.Default" loop="false"/>'
    else:
        audio_xml = '<audio silent="true"/>'

    # Icon settings
    if icon_path:
        icon_xml = f'<image id="1" src="{icon_path}" />'
    else:
        icon_xml = ''

    # Escape XML special characters
    title_escaped = title.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    message_escaped = message.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    # PowerShell script
    ps_script = f'''
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] > $null
[Windows.UI.Notifications.ToastNotification, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null

$Template = @"
<toast {scenario} duration="{duration_str}">
    <visual>
        <binding template="ToastImageAndText02">
            {icon_xml}
            <text id="1"><![CDATA[{title_escaped}]]></text>
            <text id="2"><![CDATA[{message_escaped}]]></text>
        </binding>
    </visual>
    {audio_xml}
</toast>
"@

$SerializedXml = New-Object Windows.Data.Xml.Dom.XmlDocument
$SerializedXml.LoadXml($Template)

$Toast = [Windows.UI.Notifications.ToastNotification]::new($SerializedXml)
$Toast.Tag = "ShortNotify"

$Notifier = [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("ShortNotify")
$Notifier.Show($Toast)
'''

    try:
        subprocess.run(
            ['powershell', '-Command', ps_script],
            capture_output=True,
            timeout=10
        )
    except Exception as e:
        print(f"Notification failed: {e}")