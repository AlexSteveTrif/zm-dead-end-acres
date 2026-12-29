# Makes small PNG copies of texture files, several at once. Input lines: name|source|size
param([string]$List, [string]$Out)
Add-Type -AssemblyName PresentationCore, WindowsBase
Add-Type -ReferencedAssemblies PresentationCore, WindowsBase, System.Xaml -TypeDefinition @"
using System; using System.IO; using System.Threading.Tasks; using System.Windows; using System.Windows.Media; using System.Windows.Media.Imaging;
public static class Tex { public static int Run(string[] lines, string dir) { int bad = 0;
  Parallel.ForEach(lines, new ParallelOptions { MaxDegreeOfParallelism = 8 }, l => { var p = l.Split('|'); var to = Path.Combine(dir, p[0] + ".png"); if (File.Exists(to)) return;
    try { using (var s = File.OpenRead(p[1])) { var f = BitmapFrame.Create(s, BitmapCreateOptions.PreservePixelFormat | BitmapCreateOptions.IgnoreColorProfile, BitmapCacheOption.OnLoad);
      double k = double.Parse(p[2]) / Math.Max(f.PixelWidth, f.PixelHeight); BitmapSource b = k < 1 ? new TransformedBitmap(f, new ScaleTransform(k, k)) : (BitmapSource)f;
      b = new FormatConvertedBitmap(b, PixelFormats.Bgra32, null, 0); var e = new PngBitmapEncoder(); e.Frames.Add(BitmapFrame.Create(b)); using (var o = File.Create(to)) e.Save(o); } }
    catch { System.Threading.Interlocked.Increment(ref bad); } }); return bad; } }
"@
$bad = [Tex]::Run([IO.File]::ReadAllLines($List), $Out); "made $((Get-ChildItem $Out -Filter *.png).Count) pictures, $bad failed"
