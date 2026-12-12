with Interfaces; use Interfaces;
package Ada_Kernels is
   pragma Preelaborate;
   type Bytes is array (0 .. 2147483646) of Unsigned_8;
   type Totals is array (0 .. 127) of Integer_64;
   function Kernel (N, Seed : Unsigned_32) return Unsigned_32;
   pragma Export (C, Kernel, "loop_checksum");
   function Report (P : access Bytes; N : Integer_64; T : access Totals) return Unsigned_8;
   pragma Export (C, Report, "transaction_report");
end Ada_Kernels;
