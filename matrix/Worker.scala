object ScalaWorker {
  def loop(n:Int,seed:Int):Array[Long] = {
    var state=seed
    var checksum=0
    var i=0
    while(i<n){
      state=(Integer.rotateLeft(state,5)^i)+0x9e3779b9
      checksum ^= state
      i+=1
    }
    Array(Integer.toUnsignedLong(checksum))
  }
  def report(p:Array[Byte]):Array[Long] = {
    val t=new Array[Long](128)
    var i=0
    while(i<p.length){
      val a=p(i)-48
      val b=p(i+1)-48
      val k=2*(10*a+b)
      require(a>=0 && a<=9 && b>=0 && b<=9 && k<128 && p(i+2)==9 && p(i+10)==10 &&
              (p(i+3)==43 || p(i+3)==45))
      var j=4
      var v=0
      while(j<=9){
        val d=p(i+j)-48
        require(d>=0 && d<=9)
        v=v*10+d
        j+=1
      }
      t(k)+=1
      t(k+1)+=(if(p(i+3)==45) -v else v)
      i+=11
    }
    t
  }
  def main(a:Array[String]):Unit = {
    val isLoop=a(0)=="loop"
    val n=if(isLoop) a(1).toInt else 0
    val seed=if(isLoop) a(2).toLong.toInt else 0
    val data=if(isLoop) Array.empty[Byte] else java.nio.file.Files.readAllBytes(new java.io.File(a(1)).toPath)
    for(i <- 1 to a.last.toInt){
      val start=System.nanoTime()
      val result=if(isLoop) loop(n,seed) else report(data)
      val elapsed=System.nanoTime()-start
      println(elapsed.toString+" "+result.mkString(" "))
    }
  }
}
