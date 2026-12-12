{-# LANGUAGE BangPatterns #-}
import Control.Exception (evaluate)
import Control.Monad (replicateM_, when)
import Data.Bits
import Data.IORef
import Data.Word
import qualified Data.ByteString as B
import Data.Array.IO
import GHC.Clock (getMonotonicTimeNSec)
import System.Environment (getArgs)

{-# NOINLINE kernel #-}
kernel :: Word32 -> Word32 -> Word32
kernel n seed = go 0 seed 0
  where go !i !s !acc
          | i == n = acc
          | otherwise = let v = (rotateL s 5 `xor` i) + 0x9e3779b9
                        in go (i+1) v (acc `xor` v)

report :: B.ByteString -> IO [Int]
report p = do
  t <- newArray (0,127) 0 :: IO (IOUArray Int Int)
  let scan :: Int -> IO [Int]
      scan i | i == B.length p = getElems t
             | otherwise = do
       let byte j = fromIntegral (B.index p (i+j)) :: Int
           digit j = let d = byte j-48 in if d<0 || d>9 then error "digit" else d
           k = 2*(10*digit 0+digit 1)
           v = foldl (\a j -> a*10+digit j) 0 [4..9]
       when (k>=128 || byte 2/=9 || byte 10/=10 || byte 3 `notElem` [43,45]) (error "row")
       count <- readArray t k
       cents <- readArray t (k+1)
       writeArray t k (count+1)
       writeArray t (k+1) (cents + if byte 3==45 then -v else v)
       scan (i+11)
  scan 0

main :: IO ()
main = do
  args <- getArgs
  work <- case args of
    ["loop",n,s,_] -> do
      count <- evaluate (read n)
      seed <- evaluate (read s)
      seedRef <- newIORef seed
      pure $ do
        current <- readIORef seedRef
        value <- evaluate (kernel count current)
        pure [fromIntegral value]
    ["report",path,_] -> do
      p <- B.readFile path
      pure (report p)
    _ -> error "input"
  replicateM_ (read (last args)) $ do
    start <- getMonotonicTimeNSec
    result <- work
    _ <- evaluate (sum result)
    end <- getMonotonicTimeNSec
    putStrLn (unwords (show (end-start) : map show result))
