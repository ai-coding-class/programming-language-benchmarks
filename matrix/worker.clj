(defn kernel [^long n ^long seed]
  (loop [i 0 s seed checksum 0]
    (if (= n i) [checksum]
      (let [rot (bit-or (bit-shift-left s 5) (bit-shift-right s 27))
            v (bit-and 0xffffffff (+ 0x9e3779b9 (bit-xor rot i)))]
        (recur (inc i) v (bit-xor checksum v))))))
(defn report [^bytes p]
  (let [t (long-array 128)]
    (loop [i 0]
      (if (= i (alength p)) t
        (let [a (- (aget p i) 48) b (- (aget p (+ i 1)) 48)
              k (* 2 (+ (* 10 a) b)) sign (aget p (+ i 3))
              v (loop [j 4 v 0]
                  (if (= j 10) v
                    (let [d (- (aget p (+ i j)) 48)]
                      (assert (<= 0 d 9))
                      (recur (inc j) (+ (* 10 v) d)))))]
          (assert (and (<= 0 a 9) (<= 0 b 9) (< k 128) (or (= sign 43) (= sign 45))
                       (= 9 (aget p (+ i 2))) (= 10 (aget p (+ i 10)))))
          (aset-long t k (inc (aget t k)))
          (aset-long t (inc k) (+ (aget t (inc k)) (if (= sign 45) (- v) v)))
          (recur (+ i 11)))))))
(let [[mode a b] *command-line-args*
      work (if (= mode "loop")
             (let [n (parse-long a) seed (parse-long b)] #(kernel n seed))
             (let [p (java.nio.file.Files/readAllBytes (.toPath (java.io.File. a)))] #(report p)))]
  (dotimes [_ (parse-long (last *command-line-args*))]
    (let [start (System/nanoTime) result (work) ns (- (System/nanoTime) start)]
      (apply println ns result))))
