# Adapted from thiruking/ultron-voice (Apache-2.0).
# Sets the default Windows capture endpoint to 100% and unmutes it.
$src = @'
using System;
using System.Runtime.InteropServices;

[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")]
class MMDeviceEnumerator {}

enum EDataFlow { eRender, eCapture, eAll }
enum ERole { eConsole, eMultimedia, eCommunications }

[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("A95664D2-9614-4F35-A746-DE8DB63617E6")]
interface IMMDeviceEnumerator {
  int EnumAudioEndpoints(EDataFlow dataFlow, int dwStateMask, out object devices);
  int GetDefaultAudioEndpoint(EDataFlow dataFlow, ERole role, out IMMDevice endpoint);
}
[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("D666063F-1587-4E43-81F1-B948E807363F")]
interface IMMDevice {
  int Activate(ref Guid iid, int clsCtx, IntPtr activationParams, [MarshalAs(UnmanagedType.IUnknown)] out object iface);
}
[ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("5CDF2C82-841E-4546-9722-0CF74078229A")]
interface IAudioEndpointVolume {
  int RegisterControlChangeNotify(IntPtr pNotify);
  int UnregisterControlChangeNotify(IntPtr pNotify);
  int GetChannelCount(out uint count);
  int SetMasterVolumeLevel(float levelDb, Guid context);
  int SetMasterVolumeLevelScalar(float level, Guid context);
  int GetMasterVolumeLevel(out float levelDb);
  int GetMasterVolumeLevelScalar(out float level);
  int SetChannelVolumeLevel(uint channel, float levelDb, Guid context);
  int SetChannelVolumeLevelScalar(uint channel, float level, Guid context);
  int GetChannelVolumeLevel(uint channel, out float levelDb);
  int GetChannelVolumeLevelScalar(uint channel, out float level);
  int SetMute(int mute, Guid context);
  int GetMute(out int mute);
}
public static class GenieMic {
  static IAudioEndpointVolume Capture() {
    var e = (IMMDeviceEnumerator)(new MMDeviceEnumerator());
    IMMDevice dev; e.GetDefaultAudioEndpoint(EDataFlow.eCapture, ERole.eMultimedia, out dev);
    Guid iid = new Guid("5CDF2C82-841E-4546-9722-0CF74078229A");
    object o; dev.Activate(ref iid, 1, IntPtr.Zero, out o); return (IAudioEndpointVolume)o;
  }
  public static string Fix() {
    var v = Capture(); Guid ctx = Guid.Empty; float before; int wasMuted;
    v.GetMasterVolumeLevelScalar(out before); v.GetMute(out wasMuted);
    v.SetMute(0, ctx); v.SetMasterVolumeLevelScalar(1.0f, ctx);
    float after; int muted; v.GetMasterVolumeLevelScalar(out after); v.GetMute(out muted);
    return "mic level " + Math.Round(before * 100) + "%" + (wasMuted != 0 ? " (muted)" : "") +
      " -> " + Math.Round(after * 100) + "%" + (muted != 0 ? " (muted)" : "");
  }
}
'@
try {
  Add-Type -TypeDefinition $src -Language CSharp -ErrorAction Stop
  [GenieMic]::Fix()
} catch {
  Write-Output ("mic level fix skipped: " + $_.Exception.Message)
}
