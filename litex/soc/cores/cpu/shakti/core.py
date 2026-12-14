from pathlib import Path

from migen import Signal, Instance, ClockSignal, ResetSignal, Constant

from litex import get_data_mod
from litex.soc.cores.cpu import CPU, CPU_GCC_TRIPLE_RISCV32
from litex.soc.interconnect import axi


class Shakti(CPU):
    category = "softcore"
    family = "riscv"
    name = "shakti"
    human_name = "SHAKTI E-Class"
    variants = ["standard"]
    data_width = 32
    endianness = "little"
    gcc_triple = CPU_GCC_TRIPLE_RISCV32
    gcc_flags = "-march=rv32imac_zicsr_zifencei -mabi=ilp32 -msmall-data-limit=0 -mno-relax"
    linker_output_format = "elf32-littleriscv"
    nop = "nop"
    io_regions = {0x80000000: 0x80000000}

    @property
    def mem_map(self):
        return {
            "rom": 0x00000000,
            "sram": 0x10000000,
            "main_ram": 0x40000000,
            "csr": 0xF0000000,
        }

    def __init__(self, platform, variant="standard"):
        if variant not in self.variants:
            raise ValueError(f"Unsupported SHAKTI variant: {variant}")

        self.platform = platform
        self.variant = variant
        self.reset = Signal()

        self.ibus = axi.AXILiteInterface(
            data_width=32,
            address_width=32,
        )

        self.dbus = axi.AXILiteInterface(
            data_width=32,
            address_width=32,
        )

        self.periph_buses = [self.ibus, self.dbus]
        self.memory_buses = []

        self.cpu_params = {
            "i_CLK": ClockSignal("sys"),
            "i_RST_N": ~(ResetSignal("sys") | self.reset),
        }

        self.connect_bus("master_i", self.ibus)
        self.connect_bus("master_d", self.dbus)

        self.software_interrupt = Signal()
        self.timer_interrupt = Signal()
        self.external_interrupt = Signal()
        self.mtime = Signal(64)

        self.cpu_params.update({
            "i_sb_clint_msip_put": self.software_interrupt,
            "i_EN_sb_clint_msip_put": Constant(1),
            "i_sb_clint_mtip_put": self.timer_interrupt,
            "i_EN_sb_clint_mtip_put": Constant(1),
            "i_sb_clint_mtime_put": self.mtime,
            "i_EN_sb_clint_mtime_put": Constant(1),
            "i_sb_ext_interrupt_put": self.external_interrupt,
            "i_EN_sb_ext_interrupt_put": Constant(1),
        })

        # Debug interface is not connected.
        self.cpu_params.update({
            "i_debug_server_abstractOperation_cmd": Constant(0, 47),
            "i_EN_debug_server_abstractOperation": 0,
            "i_EN_debug_server_abstractReadResponse": 0,
            "i_debug_server_haltRequest_halt_request": 0,
            "i_debug_server_resumeRequest_resume_request": 0,
            "i_debug_server_hartReset_hart_reset_v": 0,
            "i_debug_server_dm_active_dm_active": 0,
        })

        self.add_sources(platform)

    def connect_bus(self, prefix, bus):
        self.cpu_params.update({
            f"o_{prefix}_awvalid": bus.aw.valid,
            f"o_{prefix}_awaddr": bus.aw.addr,
            f"o_{prefix}_awprot": bus.aw.prot,
            f"i_{prefix}_m_awready_awready": bus.aw.ready,

            f"o_{prefix}_wvalid": bus.w.valid,
            f"o_{prefix}_wdata": bus.w.data,
            f"o_{prefix}_wstrb": bus.w.strb,
            f"i_{prefix}_m_wready_wready": bus.w.ready,

            f"o_{prefix}_bready": bus.b.ready,
            f"i_{prefix}_m_bvalid_bvalid": bus.b.valid,
            f"i_{prefix}_m_bvalid_bresp": bus.b.resp,

            f"o_{prefix}_arvalid": bus.ar.valid,
            f"o_{prefix}_araddr": bus.ar.addr,
            f"o_{prefix}_arprot": bus.ar.prot,
            f"i_{prefix}_m_arready_arready": bus.ar.ready,

            f"o_{prefix}_rready": bus.r.ready,
            f"i_{prefix}_m_rvalid_rvalid": bus.r.valid,
            f"i_{prefix}_m_rvalid_rdata": bus.r.data,
            f"i_{prefix}_m_rvalid_rresp": bus.r.resp,
        })

    def set_reset_address(self, reset_address):
        self.reset_address = reset_address
        self.cpu_params["i_resetpc"] = Constant(reset_address, 32)

    @staticmethod
    def add_sources(platform):
        rtl = Path(get_data_mod("cpu", "shakti").data_location) / "e-class"

        if not (rtl / "mkeclass_axi4lite.v").is_file():
            raise FileNotFoundError(f"Missing SHAKTI RTL: {rtl}")

        for source in sorted(rtl.glob("*.v")):
            platform.add_source(str(source))

    def do_finalize(self):
        assert hasattr(self, "reset_address")
        self.specials += Instance(
            "mkeclass_axi4lite",
            **self.cpu_params,
        )
