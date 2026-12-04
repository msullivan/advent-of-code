import Control.Monad
import Data.Array
import Data.Ix
import Data.List
import Data.List.Split
import Data.Maybe
import qualified Data.Char as C
import qualified Data.Map as Map
import qualified Data.Set as Set
import Debug.Trace

------
iread :: String -> Int
iread = read

do2 f g x = (f x, g x)

answer :: (Show a) => (String -> a) -> IO ()
answer f = interact $ (++"\n") . show . f

ord0 c = C.ord c - C.ord 'a'
chr0 i = C.chr (i + C.ord 'a')
incletter c i = chr0 ((ord0 c + i) `mod` 26)

-- splitOn1 a b = fromJust $ stripInfix a b
-- rsplitOn1 a b = fromJust $ stripInfixEnd a b

-- pull out every part of a String that can be read in
-- for some Read a and ignore the rest
readOut :: Read a => String -> [a]
readOut "" = []
readOut s = case reads s of
  [] -> readOut $ tail s
  [(x, s')] -> x : readOut s'
  _ -> error "ambiguous parse"
ireadOut :: String -> [Int]
ireadOut = readOut

traceShow' s = traceShow s s

--------


parse lines =
  listArray ((0,0), ((length $ head lines) - 1, (length lines) - 1)) (map (=='#') $ concat lines)
offset (x, y) (dx, dy) = (x+dx, y+dy)

test lines pos d =
  inRange (bounds lines) (offset pos (d, d))
  && lines ! pos
  && lines ! offset pos (d, 0)
  && lines ! offset pos (0, d)
  && lines ! offset pos (d, d)

amt lines (x, y) =
  min (bx - x) (by - y)
  where (_, (bx, by)) = bounds lines

countPos lines pos = length $ filter (test lines pos) [1..amt lines pos]

solve m = sum $ map (countPos m) (range (bounds m))

main = answer $ solve . parse . lines
