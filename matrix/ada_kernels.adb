package body Ada_Kernels is
   function Kernel (N, Seed : Unsigned_32) return Unsigned_32 is
      State : Unsigned_32 := Seed;
      Check, I : Unsigned_32 := 0;
   begin
      while I < N loop
         State := (Rotate_Left(State, 5) xor I) + 16#9e3779b9#;
         Check := Check xor State;
         I := I + 1;
      end loop;
      return Check;
   end Kernel;
   function Report (P : access Bytes; N : Integer_64; T : access Totals) return Unsigned_8 is
      A,B,K,D : Integer;
      I : Integer := 0;
      V : Integer_64;
   begin
      if N mod 11 /= 0 then return 0; end if;
      T.all := (others => 0);
      while I < Integer(N) loop
         A := Integer(P(I))-48;
         B := Integer(P(I+1))-48;
         K := 2*(10*A+B);
         if A not in 0..9 or B not in 0..9 or K >= 128 or P(I+2)/=9 or P(I+10)/=10
              or (P(I+3)/=43 and P(I+3)/=45) then return 0; end if;
         V := 0;
         for J in 4..9 loop
            D := Integer(P(I+J))-48;
            if D not in 0..9 then return 0; end if;
            V := 10*V+Integer_64(D);
         end loop;
         if P(I+3)=45 then V := -V; end if;
         T(K) := T(K)+1;
         T(K+1) := T(K+1)+V;
         I := I+11;
      end loop;
      return 1;
   end Report;
end Ada_Kernels;
