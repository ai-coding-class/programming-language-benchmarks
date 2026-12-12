let kernel n seed =
  let s = ref seed and checksum = ref 0 in
  for i = 0 to n-1 do
    s := ((((!s lsl 5) lor (!s lsr 27)) lxor i) + 0x9e3779b9) land 0xffffffff;
    checksum := !checksum lxor !s
  done;
  [|!checksum|]

let report p =
  let t = Array.make 128 0 in
  assert (String.length p mod 11 = 0);
  for row = 0 to String.length p / 11 - 1 do
    let byte j = Char.code p.[row*11+j] in
    let digit j = let d = byte j - 48 in assert (d>=0 && d<10); d in
    let k = 2*(10 * digit 0 + digit 1) in
    assert (k<128 && byte 2=9 && byte 10=10 && (byte 3=43 || byte 3=45));
    let v = ref 0 in
    for j = 4 to 9 do v := !v * 10 + digit j done;
    t.(k) <- t.(k)+1;
    t.(k+1) <- t.(k+1)+(if byte 3=45 then - !v else !v)
  done;
  t

let () =
  let a = Sys.argv in
  let work = if a.(1)="loop" then
      let n = int_of_string a.(2) and seed = int_of_string a.(3) in
      fun () -> kernel n seed
    else
      let data = In_channel.with_open_bin a.(2) In_channel.input_all in
      fun () -> report data
  in
  for _i=1 to int_of_string a.(Array.length a-1) do
    let start = Unix.gettimeofday () in
    let result = work () in
    let elapsed = Unix.gettimeofday () -. start in
    Printf.printf "%.0f" (1e9 *. elapsed);
    Array.iter (Printf.printf " %d") result;
    print_newline ()
  done
