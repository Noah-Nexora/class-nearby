using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Net;
using System.Net.NetworkInformation;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;

public sealed class Address
{
    public string Url { get; set; }
    public string Image { get; set; }
    public string Adapter { get; set; }
    public bool IsLoopback { get { return new Uri(Url).IsLoopback; } }
    public override string ToString() { return String.IsNullOrEmpty(Adapter) ? Url : Url + "  ·  " + Adapter; }
}

public sealed class Dashboard
{
    public int Online { get; set; }
    public int Port { get; set; }
    public int Remote { get; set; }
    public Address[] Addresses { get; set; }
}

internal sealed class ServerWindow : Form
{
    private readonly string dataFolder;
    private readonly string folder;
    private readonly Process server;
    private readonly Label status;
    private readonly ComboBox addresses;
    private readonly PictureBox code;
    private readonly Label networkStatus;
    private readonly Button open;
    private readonly Timer timer;
    private int port;
    private string shownImage;

    public ServerWindow(string folder, Process server)
    {
        this.server = server;
        this.folder = folder;
        dataFolder = Path.Combine(folder, "data");
        Text = "Класс рядом — сервер";
        Font = new Font("Segoe UI", 10F);
        StartPosition = FormStartPosition.CenterScreen;
        ClientSize = new Size(555, 647);
        MinimumSize = new Size(530, 685);
        BackColor = Color.FromArgb(241, 246, 255);
        ForeColor = Color.FromArgb(22, 42, 72);
        AutoScaleMode = AutoScaleMode.Dpi;

        var panel = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, Padding = new Padding(20) };
        panel.ColumnStyles.Add(new ColumnStyle(SizeType.Percent, 100F));
        Add(panel, new Label { Text = "Класс рядом", Font = new Font("Segoe UI", 25F, FontStyle.Bold),
            AutoSize = true, Anchor = AnchorStyles.None }, 53);
        status = new Label { Text = "Запуск сервера…", AutoSize = true, Anchor = AnchorStyles.None };
        Add(panel, status, 34);
        networkStatus = new Label { AutoSize = true, Anchor = AnchorStyles.None };
        Add(panel, networkStatus, 29);
        addresses = new ComboBox { DropDownStyle = ComboBoxStyle.DropDownList, Dock = DockStyle.Fill };
        addresses.SelectedIndexChanged += delegate { SetQr(); };
        Add(panel, addresses, 38);
        code = new PictureBox { SizeMode = PictureBoxSizeMode.Zoom, Dock = DockStyle.Fill };
        Add(panel, code, 199);

        var actions = new FlowLayoutPanel { AutoSize = true, Anchor = AnchorStyles.None };
        actions.Controls.Add(MakeButton("Копировать адрес", delegate {
            var selected = addresses.SelectedItem as Address;
            if (selected != null && !selected.IsLoopback) Clipboard.SetText(selected.Url);
        }));
        actions.Controls.Add(MakeButton("Телефон не подключается", ShowNetworkHelp));
        actions.Controls.Add(MakeButton("Разрешить доступ", AllowAccess));
        Add(panel, actions, 43);
        open = MakeButton("Открыть сайт преподавателя", delegate {
            if (port > 0) Process.Start(new ProcessStartInfo("http://127.0.0.1:" + port) { UseShellExecute = true });
        });
        open.Enabled = false;
        Add(panel, open, 44);
        var management = new FlowLayoutPanel { AutoSize = true, Anchor = AnchorStyles.None };
        management.Controls.Add(MakeButton("Импорт папки АОС", ImportAos));
        management.Controls.Add(MakeButton("Сбросить пароль преподавателя", ResetTeacher));
        Add(panel, management, 47);
        Add(panel, new Label { Text = "Подключите учеников к той же сети и покажите QR.\nСайт работает, пока открыто это окно.",
            AutoSize = true, TextAlign = ContentAlignment.MiddleCenter, Anchor = AnchorStyles.None }, 49);
        Controls.Add(panel);
        timer = new Timer { Interval = 1000 };
        timer.Tick += delegate { UpdateStatus(); };
        timer.Start();
    }

    private static void Add(TableLayoutPanel panel, Control control, int height)
    {
        int row = panel.RowCount++;
        panel.RowStyles.Add(new RowStyle(SizeType.Absolute, height));
        panel.Controls.Add(control, 0, row);
    }

    private static Button MakeButton(string caption, EventHandler action)
    {
        var button = new Button { Text = caption, AutoSize = true, Height = 34, Anchor = AnchorStyles.None };
        button.Click += action;
        return button;
    }

    private void UpdateStatus()
    {
        if (server.HasExited)
        {
            timer.Stop();
            open.Enabled = false;
            status.Text = "Сервер остановлен";
            MessageBox.Show(this, "Проверьте, не запущена ли другая копия и свободен ли порт 8765.\n"
                + "Подробности находятся в startup.log рядом с EXE.", Text, MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }

        try
        {
            string json = File.ReadAllText(Path.Combine(dataFolder, "dashboard.json"));
            Dashboard dashboard = new JavaScriptSerializer().Deserialize<Dashboard>(json);
            port = dashboard.Port;
            status.Text = "Сервер работает  ·  Ученики онлайн: " + dashboard.Online;
            networkStatus.Text = dashboard.Addresses.Any(item => !item.IsLoopback)
                ? "Устройств в сети за 2 минуты: " + dashboard.Remote
                : "Сетевой адрес не найден. Подключите Wi‑Fi или включите хот-спот.";
            open.Enabled = port > 0;
            string[] old = addresses.Items.Cast<Address>().Select(item => item.Url).ToArray();
            if (!old.SequenceEqual(dashboard.Addresses.Select(item => item.Url)))
            {
                var previous = addresses.SelectedItem as Address;
                foreach (Address item in dashboard.Addresses)
                {
                    item.Adapter = item.IsLoopback ? "только этот ПК" : AdapterName(new Uri(item.Url).Host);
                }
                addresses.Items.Clear();
                addresses.Items.AddRange(dashboard.Addresses);
                int index = Array.FindIndex(dashboard.Addresses, item => previous != null && item.Url == previous.Url);
                addresses.SelectedIndex = index < 0 ? 0 : index;
            }
        }
        catch (IOException) { }
    }

    private void SetQr()
    {
        var selected = addresses.SelectedItem as Address;
        if (selected == null || selected.IsLoopback)
        {
            if (code.Image != null) code.Image.Dispose();
            code.Image = null;
            shownImage = null;
            return;
        }
        if (shownImage == selected.Image) return;
        try
        {
            using (var stream = File.OpenRead(Path.Combine(dataFolder, selected.Image)))
            using (var bitmap = Image.FromStream(stream))
            {
                Image old = code.Image;
                code.Image = new Bitmap(bitmap);
                if (old != null) old.Dispose();
                shownImage = selected.Image;
            }
        }
        catch (IOException) { }
    }

    private static string AdapterName(string ip)
    {
        try
        {
            var adapterForIp = NetworkInterface.GetAllNetworkInterfaces()
                .Where(adapter => adapter.OperationalStatus == OperationalStatus.Up)
                .FirstOrDefault(adapter => adapter.GetIPProperties().UnicastAddresses
                    .Any(address => address.Address.ToString() == ip));
            return adapterForIp == null ? "" : adapterForIp.Name;
        }
        catch (NetworkInformationException) { return ""; }
    }

    private void ShowNetworkHelp(object sender, EventArgs args)
    {
        var selected = addresses.SelectedItem as Address;
        string target = selected != null && !selected.IsLoopback ? selected.Url + "/connection" : "";
        if (target != "") Clipboard.SetText(target);
        MessageBox.Show(this,
            "1. Подключите телефон к тому же Wi‑Fi, что и ПК, или к мобильному хот-споту Windows.\n\n" +
            "2. Выберите адрес соответствующего сетевого адаптера. На телефоне откройте " +
            (target == "" ? "сетевой адрес после появления Wi‑Fi." : target + " (адрес скопирован).") + "\n\n" +
            "3. Если ответа нет, нажмите «Разрешить доступ». Если это общая сеть, уточните у администратора, " +
            "разрешены ли соединения между подключёнными устройствами.", "Проверка телефона");
    }

    private void AllowAccess(object sender, EventArgs args)
    {
        var selected = addresses.SelectedItem as Address;
        if (selected == null || selected.IsLoopback)
        {
            MessageBox.Show(this, "Сначала подключите сеть и выберите её адрес.");
            return;
        }
        var url = new Uri(selected.Url);
        if (MessageBox.Show(this, "Разрешить компьютерам своей подсети открывать сайт по адресу " + selected.Url + "?",
            "Доступ по локальной сети", MessageBoxButtons.YesNo, MessageBoxIcon.Question) != DialogResult.Yes) return;
        try
        {
            using (Process helper = Process.Start(new ProcessStartInfo(Application.ExecutablePath,
                "--allow-lan " + url.Host + " " + url.Port)
            {
                UseShellExecute = true, Verb = "runas", WindowStyle = ProcessWindowStyle.Hidden,
            }))
            {
                helper.WaitForExit();
                MessageBox.Show(this, helper.ExitCode == 0
                    ? "Правило добавлено. Снова откройте адрес на телефоне."
                    : "Windows не применила правило. На учебном ПК обратитесь к администратору.");
            }
        }
        catch (System.ComponentModel.Win32Exception)
        {
            MessageBox.Show(this, "Правило не создано. Требуется разрешение администратора Windows.");
        }
    }

    private void ImportAos(object sender, EventArgs args)
    {
        using (var picker = new FolderBrowserDialog())
        {
            picker.Description = "Выберите папку courses или один раздел АОС с папками frame.";
            picker.ShowNewFolderButton = false;
            if (picker.ShowDialog(this) == DialogResult.OK)
                RunUtility((Button)sender, "--import-aos", picker.SelectedPath);
        }
    }

    private void ResetTeacher(object sender, EventArgs args)
    {
        using (var dialog = new Form { Text = "Новый пароль преподавателя", ClientSize = new Size(420, 179),
            StartPosition = FormStartPosition.CenterParent, FormBorderStyle = FormBorderStyle.FixedDialog,
            MinimizeBox = false, MaximizeBox = false })
        {
            var panel = new TableLayoutPanel { Dock = DockStyle.Fill, ColumnCount = 1, Padding = new Padding(12) };
            var first = new TextBox { UseSystemPasswordChar = true, MaxLength = 200, Dock = DockStyle.Fill, };
            var repeat = new TextBox { UseSystemPasswordChar = true, MaxLength = 200, Dock = DockStyle.Fill, };
            Add(panel, new Label { Text = "Введите новый пароль (не менее 8 символов)", AutoSize = true }, 22);
            Add(panel, first, 25);
            Add(panel, new Label { Text = "Повторите пароль", AutoSize = true }, 22);
            Add(panel, repeat, 25);
            var confirm = MakeButton("Сохранить новый пароль", delegate {
                if (first.Text.Trim().Length < 8 || first.Text != repeat.Text)
                {
                    MessageBox.Show(dialog, "Пароль должен содержать не менее 8 символов. Оба поля должны совпадать.");
                    return;
                }
                dialog.DialogResult = DialogResult.OK;
            });
            Add(panel, confirm, 45);
            dialog.AcceptButton = confirm;
            dialog.Controls.Add(panel);
            if (dialog.ShowDialog(this) == DialogResult.OK) RunUtility((Button)sender, "--reset-teacher", first.Text);
        }
    }

    private void RunUtility(Button button, string argument, string input)
    {
        string caption = button.Text;
        button.Text = argument == "--import-aos" ? "Импорт идёт…" : "Сохранение…";
        button.Enabled = false;
        Task.Factory.StartNew(() => {
            var options = Launcher.Python(folder, argument, false);
            options.RedirectStandardOutput = true;
            options.RedirectStandardError = true;
            options.StandardOutputEncoding = Encoding.UTF8;
            options.StandardErrorEncoding = Encoding.UTF8;
            using (var process = Process.Start(options))
            {
                byte[] bytes = Encoding.UTF8.GetBytes(input);
                process.StandardInput.BaseStream.Write(bytes, 0, bytes.Length);
                process.StandardInput.Close();
                string result = process.StandardOutput.ReadToEnd().Trim();
                string details = process.StandardError.ReadToEnd().Trim();
                process.WaitForExit();
                if (process.ExitCode == 0) return result;
                return "Операция завершилась ошибкой.\n" + details;
            }
        }).ContinueWith(work => {
            if (IsDisposed) return;
            button.Text = caption;
            button.Enabled = true;
            string result = work.IsFaulted ? work.Exception.GetBaseException().Message : work.Result;
            MessageBox.Show(this, result, Text);
        }, TaskScheduler.FromCurrentSynchronizationContext());
    }

    protected override void OnFormClosed(FormClosedEventArgs args)
    {
        timer.Dispose();
        if (!server.HasExited)
        {
            server.StandardInput.Close();
            if (!server.WaitForExit(5000)) server.Kill();
        }
        base.OnFormClosed(args);
    }
}

internal static class Launcher
{
    internal static ProcessStartInfo Python(string folder, string command, bool headless)
    {
        var options = new ProcessStartInfo(Path.Combine(folder, "runtime", "python.exe"))
        {
            WorkingDirectory = folder,
            UseShellExecute = false,
            CreateNoWindow = !headless,
            RedirectStandardInput = !headless,
            Arguments = "\"" + Path.Combine(folder, "src", "desktop.py") + "\" " + command,
        };
        options.EnvironmentVariables["PYTHONDONTWRITEBYTECODE"] = "1";
        options.EnvironmentVariables["PYTHONIOENCODING"] = "utf-8";
        return options;
    }

    private static int Firewall(string folder, string host, string portValue)
    {
        IPAddress ip;
        int port;
        if (!IPAddress.TryParse(host, out ip) || ip.AddressFamily != AddressFamily.InterNetwork || IPAddress.IsLoopback(ip)
            || !int.TryParse(portValue, out port) || port != 8765) return 1;
        if (!NetworkInterface.GetAllNetworkInterfaces().SelectMany(adapter => adapter.GetIPProperties().UnicastAddresses)
            .Any(address => address.Address.Equals(ip))) return 1;
        string python = Path.Combine(folder, "runtime", "python.exe");
        string id;
        using (var digest = SHA256.Create())
            id = Convert.ToBase64String(digest.ComputeHash(Encoding.UTF8.GetBytes(python))).Substring(0, 10)
                .Replace('/', '-').Replace('+', '_');
        string name = "\"Class Nearby " + ip + " " + id + "\"";
        string netsh = Path.Combine(Environment.SystemDirectory, "netsh.exe");
        var options = new ProcessStartInfo(netsh, "advfirewall firewall show rule name=" + name)
        { CreateNoWindow = true, UseShellExecute = false };
        using (var check = Process.Start(options))
        {
            check.WaitForExit();
            if (check.ExitCode == 0) return 0;
        }
        options.Arguments = "advfirewall firewall add rule name=" + name + " dir=in action=allow protocol=TCP "
            + "remoteip=localsubnet localip=" + ip + " localport=" + port + " profile=any edge=no program=\"" + python + "\"";
        using (var add = Process.Start(options))
        {
            add.WaitForExit();
            return add.ExitCode;
        }
    }

    [STAThread]
    private static void Main(string[] args)
    {
        string folder = AppDomain.CurrentDomain.BaseDirectory;
        bool headless = Array.IndexOf(args, "--headless") >= 0;
        try
        {
            if (args.Length == 3 && args[0] == "--allow-lan")
            {
                Environment.ExitCode = Firewall(folder, args[1], args[2]);
                return;
            }
            var options = Python(folder, headless ? "--headless" : "--managed", headless);
            using (Process child = Process.Start(options))
            {
                if (headless)
                {
                    child.WaitForExit();
                    Environment.ExitCode = child.ExitCode;
                }
                else
                {
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    Application.Run(new ServerWindow(folder, child));
                }
            }
        }
        catch (Exception error)
        {
            MessageBox.Show("Не удалось запустить сервер. Откройте программу из распакованной папки.\n\n" +
                error.Message, "Класс рядом", MessageBoxButtons.OK, MessageBoxIcon.Error);
            Environment.ExitCode = 1;
        }
    }
}
