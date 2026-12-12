subroutine sieve(n, flags, result) bind(C)
  use iso_c_binding
  implicit none
  integer(c_int32_t), value :: n
  integer(c_int8_t), intent(inout) :: flags(0:n)
  integer(c_int64_t), intent(out) :: result(3)
  integer(c_int32_t) :: p, k
  integer(c_int64_t) :: count, total, last
  p = 2
  do while (p*p <= n)
    if (flags(p) == 0) then
      do k = p*p, n, p
        flags(k) = 1
      end do
    end if
    p = p+1
  end do
  count = 0
  total = 0
  last = 0
  do k = 2, n
    if (flags(k) /= 0) cycle
    count = count+1
    total = total+k
    last = k
  end do
  result = [count, total, last]
end subroutine
