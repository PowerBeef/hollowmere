// SPDX-License-Identifier: MIT
// Headless NanoBoyAdvance test harness: the second opinion on every timing.
//
//   harness [--bios FILE] [--ram SEED] rom.gba [script | -] [savefile]
//
// Runs the same scripts as ../harness.c (its header lists the commands) in a
// cycle-accurate emulator. mGBA leaves out some of the hardware's delays, the
// cycle lost when the processor and the display want video memory together
// among them, so a frame can fit its three vblanks there and miss them here.
//
// Not in this harness: `audio` and `regs` (a script error), and exit status 3:
// this emulator does not report bad memory accesses. Memory can be read
// anywhere a script needs it and written in RAM, VRAM, palette and OAM.
//
// The BIOS image is --bios, else $NBA_BIOS, else bios.bin beside the program;
// without one the harness stops (exit 2) instead of timing garbage. Without a
// save file every run starts from a blank cartridge.
//
// This file is the project's own. The program it builds into contains
// NanoBoyAdvance (GPL-3.0-or-later), which `make harness-nba` fetches: it is a
// tool for this machine and no part of any ROM.
#include <nba/core.hh>
#include <nba/rom/backup/sram.hh>
#include <nba/rom/rom.hh>
#include "core.hh"

#include <cstdarg>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <memory>
#include <string>
#include <vector>
#include <unistd.h>

using namespace nba;

// The emulator's bus is private to its core, and the public interface has no
// way to the two work RAMs. An explicit instantiation may name it.
template <typename Tag, typename Tag::type Member> struct Expose { friend typename Tag::type member(Tag) { return Member; } };
struct BusTag { using type = core::Bus core::Core::*; friend type member(BusTag); };
template struct Expose<BusTag, &core::Core::bus>;

static constexpr int W = 240, H = 160;
static u32 s_screen[W * H], s_snap[W * H];
struct Screen final : VideoDevice {
    void Draw(u32 *buffer) override { memcpy(s_screen, buffer, sizeof s_screen); }
};

static std::unique_ptr<CoreBase> s_core;
static core::Core *C;
static std::vector<u8> s_rom;
static u32 s_held, s_frame, s_rng = 1;
static u64 s_until;                 // the cycle at which the next frame's vblank starts
static int s_line, s_failed;
static std::string s_blankSave;     // a save file of this run's own, removed at the end

[[noreturn]] static void finish(int status) {
    fflush(stdout);
    s_core.reset();
    if (!s_blankSave.empty()) remove(s_blankSave.c_str());
    exit(status);
}
[[noreturn]] static void die(const char *fmt, ...) {
    va_list a;
    va_start(a, fmt);
    fprintf(stderr, "harness: ");
    if (s_line) fprintf(stderr, "line %d: ", s_line);
    vfprintf(stderr, fmt, a);
    fputc('\n', stderr);
    va_end(a);
    finish(2);
}

// ---------------------------------------------------------------- parsing
static u32 num(const char *s, const char *what) {
    if (!*s) die("missing %s", what);
    char *end;
    unsigned long v = strtoul(s, &end, 0);
    if (*end) die("bad %s '%s' (an unresolved {symbol}? run the script through sym.py)", what, s);
    return (u32)v;
}
static s32 snum(const char *s, const char *what) {
    if (!*s) die("missing %s", what);
    char *end;
    long v = strtol(s, &end, 0);
    if (*end) die("bad %s '%s'", what, s);
    return (s32)v;
}
static u32 parse_keys(const char *s) {
    static const char *names[10] = { "A", "B", "SELECT", "START", "RIGHT", "LEFT", "UP", "DOWN", "R", "L" };
    if (!*s) die("missing keys");
    if (!strcmp(s, "-")) return 0;
    u32 k = 0;
    std::string buf = s;
    for (char *t = strtok(buf.data(), "|+,"); t; t = strtok(nullptr, "|+,")) {
        int i = 0;
        while (i < 10 && strcmp(t, names[i])) i++;
        if (i == 10) die("unknown key '%s'", t);
        k |= 1u << i;
    }
    return k;
}
static FILE *open_out(const char *path) {
    if (!*path) die("missing file name");
    FILE *f = fopen(path, "wb");
    if (!f) die("cannot write %s", path);
    return f;
}

// ---------------------------------------------------------------- memory
static u8 *ram(u32 ad) {
    auto &mem = (C->*member(BusTag())).memory;
    switch (ad >> 24) {
    case 2: return &mem.wram[ad & 0x3FFFF];
    case 3: return &mem.iram[ad & 0x7FFF];
    case 5: return C->GetPRAM() + (ad & 0x3FF);
    case 6: ad &= 0x1FFFF; return C->GetVRAM() + (ad >= 0x18000 ? ad - 0x8000 : ad);
    case 7: return C->GetOAM() + (ad & 0x3FF);
    }
    return nullptr;
}
static u32 peek(int bits, u32 ad) {
    ad &= ~(bits / 8 - 1u);
    u32 v = 0;
    if (const u8 *p = ram(ad)) memcpy(&v, p, bits / 8);
    else if (ad >> 24 == 4) v = bits == 8 ? C->PeekByteIO(ad) : bits == 16 ? C->PeekHalfIO(ad) : C->PeekWordIO(ad);
    else if (ad >> 24 >= 8 && ad >> 24 < 14 && (ad & 0x1FFFFFF) + bits / 8 <= s_rom.size()) memcpy(&v, &s_rom[ad & 0x1FFFFFF], bits / 8);
    else die("cannot read %08x here", ad);
    return v;
}
static void poke(int bits, u32 ad, u32 v) {
    ad &= ~(bits / 8 - 1u);
    u8 *p = ram(ad);
    if (!p) die("cannot write %08x here", ad);
    memcpy(p, &v, bits / 8);
}

// the random memory of --ram: the same bytes as harness.c gives for the seed
static void random_ram(u32 seed) {
    static constexpr u32 at[5][2] = { { 0x02000000, 0x40000 }, { 0x03000000, 0x8000 }, { 0x05000000, 0x400 }, { 0x06000000, 0x18000 }, { 0x07000000, 0x400 } };
    u32 r = seed * 0x9E3779B9u | 1;
    for (auto &[start, size] : at)
        for (u32 i = 0; i < size; i += 4) {
            r ^= r << 13; r ^= r >> 17; r ^= r << 5;
            poke(32, start + i, r);
        }
}

// ---------------------------------------------------------------- running
static u64 now() { return C->GetScheduler().GetTimestampNow(); }
// As in mGBA's harness a frame ends where the vertical blank begins, so that
// both see a script's pokes at the same moment of the display.
static void align() {
    while (C->PeekHalfIO(0x04000006) == 160) C->Run(64);
    while (C->PeekHalfIO(0x04000006) != 160) C->Run(16);
    s_until = now();
}
static void run_frames(u32 n) {
    for (int k = 0; k < 10; k++) C->SetKeyStatus((Key)k, s_held >> k & 1);
    while (n--) {
        s_until += CoreBase::kCyclesPerFrame;
        s_frame++;
        C->Run((int)(s_until - now()));         // (an instruction can end past the mark: it is not carried on)
    }
}
static u32 rnd() { s_rng ^= s_rng << 13; s_rng ^= s_rng >> 17; s_rng ^= s_rng << 5; return s_rng; }

static void shot(const char *path) {
    FILE *f = open_out(path);
    fprintf(f, "P6\n%d %d\n255\n", W, H);
    for (u32 c : s_screen) {
        const u8 rgb[3] = { (u8)(c >> 16), (u8)(c >> 8), (u8)c };
        fwrite(rgb, 1, 3, f);
    }
    fclose(f);
}

static void compare(const char *name, const char *file, const char *max) {
    if (!*name) die("cmp needs a name");
    int n = 0, x0 = W, y0 = H, x1 = 0, y1 = 0;
    for (int y = 18; y < 134; y++)
        for (int x = 0; x < W; x++)
            if (s_screen[y * W + x] != s_snap[y * W + x]) {
                n++;
                x0 = std::min(x0, x); x1 = std::max(x1, x);
                y0 = std::min(y0, y); y1 = std::max(y1, y);
            }
    printf("CMP %s %d %d %d %d %d\n", name, n, n ? x0 : 0, n ? y0 : 0, x1, y1);
    if (n && *file && strcmp(file, "-")) shot(file);
    if (*max && (u32)n > num(max, "maximum")) {
        s_failed++;
        printf("EXPECT FAILED line %d: %s: %d pixels differ, at most %s allowed\n", s_line, name, n, max);
    }
}

static bool holds(long long have, const std::string &op, long long want) {
    if (op == "==") return have == want;
    if (op == "!=") return have != want;
    if (op == "<") return have < want;
    if (op == "<=") return have <= want;
    if (op == ">") return have > want;
    if (op == ">=") return have >= want;
    die("unknown comparison '%s'", op.c_str());
}

// (frames: how many it may run until it is true)
static void expect(int bits, bool sgn, const char *a1, const char *op, const char *a3, u32 frames, const char *text) {
    u32 ad = num(a1, "address");
    long long want = sgn ? (long long)snum(a3, "value") : (long long)num(a3, "value"), have;
    while (true) {
        u32 v = peek(bits, ad);
        have = sgn ? (long long)(s32)v : (long long)v;
        if (holds(have, op, want)) return;
        if (!frames--) break;
        run_frames(1);
    }
    s_failed++;
    printf("EXPECT FAILED line %d: [%s] is %lld, expected %s %lld%s%s\n", s_line, a1, have, op, want, *text ? ": " : "", text);
}

static std::vector<u8> read_file(const std::string &path, const char *what) {
    std::ifstream f(path, std::ios::binary);
    if (!f) die("cannot read %s %s", what, path.c_str());
    return std::vector<u8>(std::istreambuf_iterator<char>(f), {});
}

static void command(char *line) {
    char cmd[64] = "", a1[256] = "", a2[256] = "", a3[256] = "";
    int used = 0;
    int n = sscanf(line, "%63s %255s %255s %255s%n", cmd, a1, a2, a3, &used);
    if (n <= 0 || cmd[0] == '#') return;
    std::string c = cmd, text = n >= 4 ? line + used : "";
    text.erase(0, text.find_first_not_of(' '));
    text.erase(text.find_last_not_of("\r\n") + 1);
    int bits = c.ends_with("32") ? 32 : c.ends_with("16") ? 16 : 8;

    if (c == "hold") s_held = parse_keys(a1);
    else if (c == "run") run_frames(num(a1, "frame count"));
    else if (c == "tap") {
        u32 old = s_held;
        s_held = parse_keys(a1);
        run_frames(n > 2 ? num(a2, "frame count") : 2);
        s_held = old;
        run_frames(2);
    }
    else if (c == "seed") s_rng = num(a1, "seed") | 1;
    else if (c == "monkey") {
        // (the same keys as harness.c gives for the same seed)
        int left = (int)num(a1, "frame count");
        u32 mask = num(a2, "key mask");
        while (left > 0) {
            u32 k = rnd() & rnd() & mask;
            if ((rnd() & 3) == 0) k |= 64 & mask;
            int d = std::min<int>(4 + rnd() % 57, left);
            s_held = k; run_frames(d); left -= d;
        }
        s_held = 0;
    }
    else if (c == "shot") shot(a1);
    else if (c == "snap") memcpy(s_snap, s_screen, sizeof s_snap);
    else if (c == "cmp") compare(a1, a2, a3);
    else if (c == "peek8" || c == "peek16" || c == "peek32") printf("%s = %u\n", a1, peek(bits, num(a1, "address")));
    else if (c == "peeks32") printf("%s = %d\n", a1, (s32)peek(32, num(a1, "address")));
    else if (c == "poke8" || c == "poke16" || c == "poke32") poke(bits, num(a1, "address"), num(a2, "value"));
    else if (c == "expect8" || c == "expect16" || c == "expect32") expect(bits, false, a1, a2, a3, 0, text.c_str());
    else if (c == "expects32") expect(32, true, a1, a2, a3, 0, text.c_str());
    else if (c == "wait8" || c == "wait16" || c == "wait32") {
        char max[32] = "";
        int skip = 0;
        sscanf(text.c_str(), "%31s %n", max, &skip);
        expect(bits, false, a1, a2, a3, num(max, "number of frames"), text.c_str() + skip);
    }
    else if (c == "fill") {
        u32 ad = num(a1, "address"), len = num(a2, "length"), b = num(a3, "byte") & 255;
        for (u32 i = 0; i < len; i += 4) poke(32, ad + i, b * 0x01010101u);
    }
    else if (c == "dump") {
        u32 ad = num(a1, "address"), len = num(a2, "length");
        FILE *f = open_out(a3);
        for (u32 i = 0; i < len; i++) fputc((int)peek(8, ad + i), f);
        fclose(f);
    }
    else if (c == "echo") {
        const char *t = strstr(line, "echo") + 4;
        if (*t == ' ') t++;
        fputs(t, stdout);
        if (!strchr(t, '\n')) fputc('\n', stdout);
    }
    else if (c == "frame") printf("frame %u\n", s_frame);
    else if (c == "audio" || c == "regs") die("'%s' is only in the mGBA harness", cmd);
    else die("unknown command '%s'", cmd);
}

int main(int argc, char **argv) {
    std::string bios = getenv("NBA_BIOS") ? getenv("NBA_BIOS")
                                          : (std::filesystem::read_symlink("/proc/self/exe").parent_path() / "bios.bin").string();
    u32 ramSeed = 0;
    int ai = 1;
    for (; ai < argc && !strncmp(argv[ai], "--", 2); ai++) {
        if (!strcmp(argv[ai], "--version")) { puts("NanoBoyAdvance " NBA_VERSION); return 0; }
        else if (!strcmp(argv[ai], "--lenient")) { }            // (there are no emulator errors to forgive)
        else if (!strcmp(argv[ai], "--bios") && ai + 1 < argc) bios = argv[++ai];
        else if (!strcmp(argv[ai], "--ram") && ai + 1 < argc) ramSeed = num(argv[++ai], "seed");
        else { fprintf(stderr, "harness: unknown option %s\n", argv[ai]); return 2; }
    }
    if (argc - ai < 1) { fprintf(stderr, "usage: harness [--bios FILE] [--ram SEED] rom.gba [script | -] [savefile]   or   harness --version\n"); return 2; }
    const char *script = argc - ai > 1 ? argv[ai + 1] : "-";
    s_rom = read_file(argv[ai], "ROM");
    std::vector<u8> image = read_file(bios, "the BIOS image");
    if (image.size() != 0x4000) die("%s is not a GBA BIOS (%zu bytes, not 16384)", bios.c_str(), image.size());
    std::string save;
    if (argc - ai > 2) save = argv[ai + 2];
    else {
        std::string t = (std::filesystem::temp_directory_path() / "nba-save-XXXXXX").string();
        int fd = mkstemp(t.data());
        if (fd < 0) die("cannot make a temporary save file");
        close(fd);
        save = s_blankSave = t;
    }

    auto config = std::make_shared<Config>();
    config->skip_bios = true;
    config->video_dev = std::make_shared<Screen>();
    s_core = CreateCore(config);
    C = static_cast<core::Core *>(s_core.get());
    C->Attach(image);
    try {
        C->Attach(ROM{std::vector<u8>(s_rom), std::make_unique<SRAM>(save), nullptr, 0x01FFFFFF});
    } catch (const std::exception &e) { die("%s", e.what()); }
    C->Reset();
    if (ramSeed) random_ram(ramSeed);
    align();

    FILE *in = strcmp(script, "-") ? fopen(script, "r") : stdin;
    if (!in) die("cannot read script %s", script);
    char line[1024];
    while (fgets(line, sizeof line, in)) {
        s_line++;
        command(line);
        fflush(stdout);
    }
    finish(s_failed ? 1 : 0);
}
