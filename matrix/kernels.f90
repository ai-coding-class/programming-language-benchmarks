module kernels
  use iso_c_binding
  implicit none
  type, bind(C) :: bucket
    integer(c_int64_t) :: count, cents
  end type
contains
  function loop_checksum(n, seed) result(check) bind(C)
    integer(c_int32_t), value :: n, seed
    integer(c_int32_t) :: check, state, i
    state = seed
    check = 0
    do i = 0, n-1
      ! Build with -fwrapv for the 32-bit modular addition.
      state = ieor(ishftc(state,5),i) + int(z'9E3779B9',c_int32_t)
      check = ieor(check,state)
    end do
  end function

  function transaction_report(data, n, totals) result(ok) bind(C)
    integer(c_int8_t), intent(in) :: data(0:*)
    integer(c_size_t), value :: n
    type(bucket), intent(out) :: totals(0:63)
    logical(c_bool) :: ok
    integer(c_size_t) :: i,j
    integer :: a,b,id,v,digit
    totals = bucket(0,0)
    ok = .false.
    if (mod(n,11_c_size_t) /= 0) return
    do i=0,n-1,11
      a=data(i)-48
      b=data(i+1)-48
      id=10*a+b
      if (a<0.or.a>9.or.b<0.or.b>9.or.id>=64) return
      if (data(i+2)/=9.or.data(i+10)/=10.or.(data(i+3)/=43.and.data(i+3)/=45)) return
      v=0
      do j=i+4,i+9
        digit=data(j)-48
        if (digit<0.or.digit>9) return
        v=v*10+digit
      end do
      totals(id)%count=totals(id)%count+1
      totals(id)%cents=totals(id)%cents+merge(-v,v,data(i+3)==45)
    end do
    ok = .true.
  end function
end module
