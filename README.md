# One display for Fedora

This is a worked example for the [RLD Fedora workstation foundation](https://github.com/rpembry/rld-foundation). Keep the host desktop on your main display. Give the second display to the guest, share one folder, then try a job that saves one notification per batch of work.

The choices here are intentionally personal. Change the parts that would annoy you before using the VM for daily work.

| Decision | Why choose it | Where to diverge |
| --- | --- | --- |
| A 1920 × 1080 secondary display | The guest gets a full desktop while the primary display keeps the host controls. | Try `rld window` first on a laptop. With scaling, check the logical monitor size. If changing resolution, review both `host/viewer` and `host/start` in the foundation. |
| A read-only view of my files | Both desktops can read familiar files while keeping application state separate. | This example exposes only a new directory of sample files. Add your own selected folders privately after considering what the VM can read. |
| An inbox for ordinary interruptions | A message can wait until after a meeting. | Use the guest's **Notifications** app for review. Critical GNOME notices can still interrupt. Application-specific popups need separate settings. |
| Quiet from 10 p.m. to 7 a.m. Eastern | A successful routine job can wait. | Set the time zone in the example policy and guest independently. Reserve an essential override for something you would actually get out of bed to fix. |
| One local card per new batch | Five items trigger a review. The sixth can wait for the next batch. | Change `batch_size` in `guest/review.json`. Replace the synthetic count with a number from your own trusted tool. |

## Try the idea before installing

Use a fresh foundation checkout. Run these commands from this example directory on Fedora. Adjust the adjacent directory name to match your checkout.

```sh
base="$(realpath ../rld-foundation)"
python3 -B test.py "$base"
python3 stage.py "$base"
```

The test uses the foundation's local Python backend, inbox CLI and quiet-hour evaluator with temporary files. It checks repeated observations, transitions, rejected inputs and two simulated phone previews. It boots no VM and needs no account or network. The second command previews file changes.

## Stage the workstation

Read the foundation prerequisites first. On a new installation, run as the desktop owner with UID 1000. Inspect the three files under `guest/` before sharing or running them.

```sh
python3 stage.py "$base" --apply
(
  cd "$base" || exit
  RLD_USER="$(id -un)" RLD_TIMEZONE=America/New_York ./create
)
```

The staging step creates `~/PublicExample` on the host, copies the three sample files there and appends the name from [home.folders](home.folders) to the foundation's `host/home.folders`. It refuses an existing sample directory or a populated folder list. The foundation builds and launches the VM. Supply a local ISO as the argument to `./create` if you already have it. Keep the checkout in place while its services use it.

The host owns the files. The guest has a separate writable home and reads the example via `~/Host/PublicExample`. A read-only mount still lets the guest copy everything inside a shared folder, including hidden files. Keep secrets and browser profiles out of it.

### Check the display and input first

Open `rld` from the host. Click in the guest, open a text editor and try a few single taps, a shifted symbol and a held key. Test with ordinary text before using passwords. Press left Ctrl + left Alt to release input. Keep a host terminal available for `rld leave` to close the viewer without powering off the VM. Reopen with `rld window` if the selected display or shortcut handling feels wrong. The viewer forwards input through SPICE. The guest uses a virtual PS/2 keyboard and USB tablet pointer. The hardware remains attached to the host.

### Save two cards from a series of readings

Run these commands in the guest. The initial zero clears any previous batch.

```sh
cd ~/Host/PublicExample
for count in 0 4 5 8 0 6; do python3 inbox.py "$count"; done
rld-notices list --search 'Review queue'
rld-script history sample-review --limit 6
```

The first five-item crossing saves one card. Eight keeps that batch open. Zero closes it and six starts the next batch. Look for two new cards, one for five and one for six. No phone message is sent.

The [job](guest/review.py) runs in the foundation's disposable container with a count and configuration. It never scans shared files. The runner records the transition and keeps state between calls. The [guest wrapper](guest/inbox.py) then writes the local card. If that final write fails, the count has already been recorded. Check history before repeating a reading. This example assumes a single caller.

### Preview a phone request

```sh
rld-script run ./review.py --name sample-preview --config ./review.json --dry-run -- 5 --preview-push
```

Expect one proposed notice and zero accepted deliveries. The sample rejects this option without `--dry-run`. Previewing does not check a live Pushover account or handset.

[notifications.json](notifications.json) is an optional policy for the host broker. Staging leaves it alone. The minimum interval is five minutes per priority. Routine requests wait through the quiet window. A justified essential request can bypass that window. The policy enables delivery, so review existing queue entries and credentials before adopting it. For a new host, use an owner-only regular file at `~/.config/rld/notifications.json` with mode 0600. Keep credentials entirely outside both repositories. Test the guest's ordinary inbox first.

## Make it yours

For browser parity, start with the same browser version, bookmarks, preferred tab layout and a short list of reviewed extensions. Sign in again inside the guest. Keep host-only helpers, cookies, account tokens, password stores and machine-specific configuration private.

Record the two source revisions, chosen ISO checksum, folder names, any customizations and the observed test results in a private change log. A rebuild recreates software. Save irreplaceable guest files separately.

To undo this example, shut down with `rld stop` and wait until the VM is inactive. Remove the `PublicExample` line from the foundation's `host/home.folders` and move the host sample directory aside. The next boot picks up the changed list. Inbox cards and job history remain in the guest.
